from app.auth import create_player_bearer_token, verify_player_bearer_token


def test_signed_player_bearer_round_trip_and_tamper_rejection():
    secret = "test-secret-with-at-least-thirty-two-bytes"
    token = create_player_bearer_token("player-1", 2000, secret, lambda: 1000)
    assert verify_player_bearer_token(token, secret, lambda: 1000) == "player-1"
    assert verify_player_bearer_token(token, "wrong-secret", lambda: 1000) is None
    assert (
        verify_player_bearer_token(
            "player-2" + token[token.index(".") :], secret, lambda: 1000
        )
        is None
    )
    assert verify_player_bearer_token(token, secret, lambda: 2000) is None
