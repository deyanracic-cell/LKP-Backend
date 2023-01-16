import dataclasses


@dataclasses.dataclass
class SecurityTokenData:
    access_token: str
    refresh_token: str
    expires_in: float
