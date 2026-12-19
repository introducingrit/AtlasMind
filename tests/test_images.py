
from services import image_service


def test_empty_destination():

    assert (
        image_service.get_destination_image("")
        is None
    )


def test_image_service_without_key(monkeypatch):

    monkeypatch.setattr(
        image_service,
        "UNSPLASH_ACCESS_KEY",
        ""
    )

    assert (
        image_service.get_unsplash_image("Paris")
        is None
    )


def test_image_network_failure(monkeypatch):

    def fail_request(*args, **kwargs):

        raise image_service.requests.ConnectionError(
            "Simulated connection failure"
        )

    monkeypatch.setattr(
        image_service,
        "UNSPLASH_ACCESS_KEY",
        "test-key"
    )

    monkeypatch.setattr(
        image_service.requests,
        "get",
        fail_request
    )

    assert (
        image_service.get_unsplash_image("Paris")
        is None
    )
