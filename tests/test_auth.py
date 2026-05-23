from tests.conftest import autenticar_teste


def test_logout_revoga_token_atual(client, base_de_dados_para_testes):
    test_client, _ = client
    token = autenticar_teste(test_client, "admin@example.com", "123456")

    logout_response = test_client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert logout_response.status_code == 200

    me_response = test_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_response.status_code == 401
