"""
용도: IAP로 보호된 MLflow 서버(Cloud Run 직접 연결)에 기록할 수 있게 연결한다.
    키 파일 없이, 내 Google 사용자 인증으로 기록용 서비스 계정을 가장해 짧은 토큰을
    받는다. 토큰은 환경 변수(MLFLOW_TRACKING_TOKEN)에만 두고 파일·로그에 쓰지 않는다.
    로컬·개발자 계정에서 기록하는 용도다. 앱 서버에서 쓰는 용도가 아니다.
의존성: Python>=3.11 (mlflow 3.19 요구), mlflow==3.19.0 (서버와 같은 버전),
    google-auth>=2.30, requests
설정(환경 변수):
    MLFLOW_TRACKING_URI   서버 주소. https만 받는다. 예: https://mlflow.example.com
    MLFLOW_CLIENT_SA      가장할 서비스 계정 이메일
    MLFLOW_IAP_CLIENT_ID  (선택) 있으면 이 OAuth 클라이언트 ID를 audience로 한 OIDC
                          ID 토큰을 쓴다. 없으면 서명된 서비스 계정 JWT를 쓴다.
사용 예:
    # 한 번: gcloud auth application-default login
    from mlflow_auth import connect
    connect()  # 이후 mlflow.log_* 를 그대로 쓴다
출처: IAP 프로그램 인증 https://cloud.google.com/iap/docs/authentication-howto
"""

import json
import os
import threading
import time

import google.auth
import google.auth.exceptions
import requests
from google.auth import impersonated_credentials
from google.auth.transport.requests import AuthorizedSession, Request

CLOUD_PLATFORM_SCOPE = ["https://www.googleapis.com/auth/cloud-platform"]
TOKEN_LIFETIME_SEC = 3600
JWT_TTL_SEC = 3500  # IAP 상한 3600초보다 짧게 (시계 차이 여유)
REFRESH_EVERY_SEC = 45 * 60  # 수명 1시간보다 일찍 갱신
RETRY_AFTER_SEC = 60  # 갱신 실패 시 다시 시도할 간격
SIGN_JWT_URL = (
    "https://iamcredentials.googleapis.com/v1/projects/-/serviceAccounts/{sa}:signJwt"
)

# 갱신 스레드는 프로세스당 하나만 둔다. connect()를 다시 부르면 대상만 바꾼다.
_target: dict[str, str] = {}
_refresher: threading.Thread | None = None
_lock = threading.Lock()


def _signed_jwt(client_sa: str, tracking_uri: str) -> str:
    """서비스 계정으로 서명한 JWT (aud = 서비스 URL/*)."""
    source, _ = google.auth.default(scopes=CLOUD_PLATFORM_SCOPE)
    now = int(time.time())
    payload = {
        "iss": client_sa,
        "sub": client_sa,
        "aud": f"{tracking_uri.rstrip('/')}/*",
        "iat": now,
        "exp": now + JWT_TTL_SEC,
    }
    resp = AuthorizedSession(source).post(
        SIGN_JWT_URL.format(sa=client_sa),
        json={"payload": json.dumps(payload)},
        timeout=30,
    )
    if not resp.ok:
        # 응답·URL에 계정 주소가 들어 있으므로 상태 코드만 남긴다.
        raise RuntimeError(f"signJwt 실패 (HTTP {resp.status_code})")
    return resp.json()["signedJwt"]


def _id_token(client_sa: str, client_id: str) -> str:
    """서비스 계정을 가장해 받은 OIDC ID 토큰 (audience = OAuth 클라이언트 ID)."""
    source, _ = google.auth.default(scopes=CLOUD_PLATFORM_SCOPE)
    target = impersonated_credentials.Credentials(
        source_credentials=source,
        target_principal=client_sa,
        target_scopes=CLOUD_PLATFORM_SCOPE,
        lifetime=TOKEN_LIFETIME_SEC,
    )
    creds = impersonated_credentials.IDTokenCredentials(
        target, target_audience=client_id, include_email=True
    )
    creds.refresh(Request())
    return creds.token


def _fetch_token(client_sa: str, tracking_uri: str) -> str:
    """방식을 골라 토큰을 받는다. 실패 메시지에는 계정·주소·토큰을 넣지 않는다."""
    client_id = os.environ.get("MLFLOW_IAP_CLIENT_ID")
    try:
        if client_id:
            return _id_token(client_sa, client_id)
        return _signed_jwt(client_sa, tracking_uri)
    except (google.auth.exceptions.GoogleAuthError, requests.RequestException) as e:
        # 원래 예외 메시지에 계정 주소가 있을 수 있어 유형 이름만 남기고 끊는다.
        raise RuntimeError(f"MLflow 토큰 발급 실패 ({type(e).__name__})") from None


def _refresh_loop() -> None:
    """주기적으로 토큰을 새로 받아 환경 변수를 바꾼다."""
    delay = REFRESH_EVERY_SEC
    while True:
        time.sleep(delay)
        with _lock:
            sa, uri = _target["sa"], _target["uri"]
        try:
            os.environ["MLFLOW_TRACKING_TOKEN"] = _fetch_token(sa, uri)
            delay = REFRESH_EVERY_SEC
        except RuntimeError:
            # 기존 토큰은 만료 전까지 유효하다. 계속 실패하면 요청이 401로 드러난다.
            delay = RETRY_AFTER_SEC


def connect(
    tracking_uri: str | None = None,
    client_sa: str | None = None,
    keep_fresh: bool = True,
) -> None:
    """MLflow가 쓰는 환경 변수(MLFLOW_TRACKING_URI, MLFLOW_TRACKING_TOKEN)를 채운다.

    Args:
        tracking_uri: 서버 주소. 없으면 MLFLOW_TRACKING_URI 환경 변수.
        client_sa: 가장할 서비스 계정 이메일. 없으면 MLFLOW_CLIENT_SA 환경 변수.
        keep_fresh: True면 백그라운드 스레드가 45분마다 토큰을 새로 받는다.

    Raises:
        ValueError: 설정이 없거나 주소가 https가 아닐 때 (토큰이 평문으로 나가지 않게).
        RuntimeError: 토큰 발급에 실패했을 때.
    """
    import mlflow

    global _refresher
    uri = tracking_uri or os.environ.get("MLFLOW_TRACKING_URI")
    sa = client_sa or os.environ.get("MLFLOW_CLIENT_SA")
    if not uri or not sa:
        raise ValueError("MLFLOW_TRACKING_URI와 MLFLOW_CLIENT_SA가 필요하다")
    if not uri.startswith("https://"):
        raise ValueError("MLFLOW_TRACKING_URI는 https:// 주소여야 한다")

    os.environ["MLFLOW_TRACKING_TOKEN"] = _fetch_token(sa, uri)
    os.environ["MLFLOW_TRACKING_URI"] = uri
    mlflow.set_tracking_uri(uri)

    with _lock:
        _target.update(sa=sa, uri=uri)
        if keep_fresh and _refresher is None:
            _refresher = threading.Thread(
                target=_refresh_loop, name="mlflow-token-refresh", daemon=True
            )
            _refresher.start()


if __name__ == "__main__":
    import mlflow

    # 예시: export MLFLOW_TRACKING_URI=https://mlflow.example.com
    #       export MLFLOW_CLIENT_SA=YOUR_CLIENT_SA
    connect()
    print(mlflow.get_tracking_uri() == os.environ["MLFLOW_TRACKING_URI"])
