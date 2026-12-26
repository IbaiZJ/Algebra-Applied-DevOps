from app.passwords import hash_password, verify_password


def test_the_correct_password_is_accepted():
    assert verify_password("correct horse", hash_password("correct horse"))


def test_a_wrong_password_is_rejected():
    assert not verify_password("wrong horse", hash_password("correct horse"))


def test_the_hash_does_not_contain_the_password():
    assert "correct horse" not in hash_password("correct horse")


def test_the_same_password_gives_different_hashes():
    assert hash_password("correct horse") != hash_password("correct horse")


def test_a_damaged_hash_is_rejected_without_an_error():
    assert not verify_password("correct horse", "not a hash")
