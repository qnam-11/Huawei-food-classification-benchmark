import pytest

from app.config import settings
from app.services.model import load_model
from app.services.predictor import predict
from app.services.preprocess import load_image
from tests.conftest import FIXTURES, checkpoints_present

pytestmark = pytest.mark.skipif(
    not checkpoints_present(), reason="checkpoint not present"
)


@pytest.fixture(scope="module")
def loaded():
    return load_model(settings.model_file, settings.torch_device())


def test_pho_is_recognized(loaded):
    image = load_image((FIXTURES / "pho.jpg").read_bytes())
    result = predict(loaded, image, settings.unknown_threshold)
    assert result is not None
    assert result.slug == "pho"
    assert result.confidence >= 0.5


def test_low_confidence_is_unknown(loaded):
    image = load_image((FIXTURES / "pho.jpg").read_bytes())
    assert predict(loaded, image, 1.01) is None
