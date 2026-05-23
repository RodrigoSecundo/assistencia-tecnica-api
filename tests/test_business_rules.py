from tests.conftest import autenticar_teste, criar_ordem_teste


def test_nao_permite_concluir_ordem_sem_tecnico(client, base_de_dados_para_testes):
    test_client, _ = client
    token = autenticar_teste(test_client, "atendente@example.com", "123456")
    order_id = criar_ordem_teste(base_de_dados_para_testes["session_factory"], base_de_dados_para_testes["client"].id)

    response = test_client.post(
        f"/api/v1/service-orders/{order_id}/close",
        json={"notes": "Tentativa de fechamento"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 400
    assert "não pode ser concluída sem técnico" in response.json()["detail"].lower()


def test_tecnico_nao_recebe_mais_de_cinco_ordens_ativas(client, base_de_dados_para_testes):
    test_client, _ = client
    token = autenticar_teste(test_client, "atendente@example.com", "123456")
    technician_id = base_de_dados_para_testes["technician"].id
    client_id = base_de_dados_para_testes["client"].id

    for _ in range(5):
        criar_ordem_teste(base_de_dados_para_testes["session_factory"], client_id, technician_id=technician_id)

    sixth_order_id = criar_ordem_teste(base_de_dados_para_testes["session_factory"], client_id)
    response = test_client.patch(
        f"/api/v1/service-orders/{sixth_order_id}/assign-technician",
        json={"technician_id": technician_id},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 400
    assert "no máximo 5 ordens" in response.json()["detail"].lower()
