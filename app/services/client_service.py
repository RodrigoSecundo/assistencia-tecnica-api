from app.core.exceptions import BadRequestException, NotFoundException
from app.repositories.client_repository import ClientRepository
from app.schemas.client import ClientCreate, ClientRead, ClientUpdate
from app.services.cep_service import CepService


class ClientService:
    def __init__(self, db) -> None:
        self.db = db
        self.client_repository = ClientRepository(db)
        self.cep_service = CepService()

    def criar(self, payload: ClientCreate) -> ClientRead:
        if self.client_repository.buscar_por_cpf(payload.cpf):
            raise BadRequestException("Já existe cliente com este CPF")
        if self.client_repository.buscar_por_email(payload.email):
            raise BadRequestException("Já existe cliente com este e-mail")

        address = self.cep_service.consultar(payload.cep)
        client = self.client_repository.criar(
            name=payload.name,
            cpf=payload.cpf,
            phone=payload.phone,
            email=payload.email,
            cep=address["cep"],
            street=address["street"],
            number=payload.number,
            neighborhood=address["neighborhood"],
            city=address["city"],
            state=address["state"],
            complement=payload.complement,
            address_reference=payload.address_reference,
        )
        self.db.commit()
        self.db.refresh(client)
        return ClientRead.model_validate(client)

    def listar(self, search: str | None = None) -> list[ClientRead]:
        return [ClientRead.model_validate(client) for client in self.client_repository.listar(search=search)]

    def obter(self, client_id: int) -> ClientRead:
        client = self.client_repository.buscar_por_id(client_id)
        if not client:
            raise NotFoundException("Cliente não encontrado")
        return ClientRead.model_validate(client)

    def atualizar(self, client_id: int, payload: ClientUpdate) -> ClientRead:
        client = self.client_repository.buscar_por_id(client_id)
        if not client:
            raise NotFoundException("Cliente não encontrado")

        if payload.email and payload.email != client.email:
            if self.client_repository.buscar_por_email(payload.email):
                raise BadRequestException("Já existe cliente com este e-mail")
            client.email = payload.email

        if payload.name is not None:
            client.name = payload.name
        if payload.phone is not None:
            client.phone = payload.phone
        if payload.number is not None:
            client.number = payload.number
        if payload.complement is not None:
            client.complement = payload.complement
        if payload.address_reference is not None:
            client.address_reference = payload.address_reference

        if payload.cep is not None:
            address = self.cep_service.consultar(payload.cep)
            client.cep = address["cep"]
            client.street = address["street"]
            client.neighborhood = address["neighborhood"]
            client.city = address["city"]
            client.state = address["state"]

        self.db.commit()
        self.db.refresh(client)
        return ClientRead.model_validate(client)
