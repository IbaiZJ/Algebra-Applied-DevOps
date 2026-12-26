from app.tokens import hash_token, new_token


def test_every_token_is_different():
    assert new_token() != new_token()


def test_the_stored_value_is_not_the_token():
    token = new_token()

    assert hash_token(token) != token


def test_the_same_token_always_gives_the_same_stored_value():
    assert hash_token("abc") == hash_token("abc")
