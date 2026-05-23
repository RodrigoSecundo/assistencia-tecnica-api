import httpx

from app.core.config import settings
from app.core.exceptions import BadRequestException


class CepService:
    def consultar(self, cep: str) -> dict[str, str]:
        response = httpx.get(f"{settings.viacep_base_url}/{cep}/json/", timeout=10.0)
        if response.status_code != 200:
            raise BadRequestException("Não foi possível consultar o CEP informado")

        data = response.json()
        if data.get("erro"):
            raise BadRequestException("CEP não encontrado")

        return {
            "cep": cep,
            "street": data.get("logradouro") or "Não informado",
            "neighborhood": data.get("bairro") or "Não informado",
            "city": data.get("localidade") or "Não informado",
            "state": data.get("uf") or "NI",
        }
