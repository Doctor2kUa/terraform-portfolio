import jwt
from pydantic import BaseModel, Field


class MSAzureAccessTokenHeaderSchema(BaseModel):
    typ: str | None = None
    nonce: str | None = None
    alg: str | None = None
    x5t: str | None = None
    kid: str | None = None


class MSAzureAccessTokenBodySchema(BaseModel):
    aud: str | None = None
    iss: str | None = None
    iat: int | None = None
    nbf: int | None = None
    exp: int = 0
    aio: str | None = None
    app_displayname: str | None = None
    appid: str | None = None
    appidacr: str | None = None
    idp: str | None = None
    idtyp: str | None = None
    oid: str | None = None
    rh: str | None = None
    roles: list[str] | None = Field(default_factory=list)  # type: ignore[arg-type]
    sub: str | None = None
    tenant_region_scope: str | None = None
    tid: str | None = None
    uti: str | None = None
    ver: str | None = None
    wids: list[str] | None = Field(default_factory=list)  # type: ignore[arg-type]
    xms_idrel: str | None = None
    xms_tcdt: int | None = None


class MSAzureAccessDecodedTokenSchema(BaseModel):
    header: MSAzureAccessTokenHeaderSchema
    body: MSAzureAccessTokenBodySchema


def decode_azure_access_token(token: str) -> MSAzureAccessDecodedTokenSchema:
    try:
        header = jwt.get_unverified_header(token)
        body = jwt.decode(token, options={"verify_signature": False})
    except (jwt.PyJWTError, jwt.exceptions.DecodeError) as e:
        print("PyJWTError exception occurred", str(e))
        return MSAzureAccessDecodedTokenSchema(
            header=MSAzureAccessTokenHeaderSchema(),
            body=MSAzureAccessTokenBodySchema(),
        )

    try:
        token_header = MSAzureAccessTokenHeaderSchema(**header)
        token_body = MSAzureAccessTokenBodySchema(**body)
    except ValueError as e:
        print("ValueError exception occurred", str(e))
        return MSAzureAccessDecodedTokenSchema(
            header=MSAzureAccessTokenHeaderSchema(),
            body=MSAzureAccessTokenBodySchema(),
        )

    return MSAzureAccessDecodedTokenSchema(header=token_header, body=token_body)
