
from openwakeword.model import Model

# custom packages
from wakeword.detector import WakeWordDetector


# Instantiate the model(s)
model = Model(
    wakeword_models=["wakeword/model/Hey_Pixie.onnx"],  # can also leave this argument empty to load all of the included pre-trained models
    inference_framework='onnx'
)

d = WakeWordDetector("model/Hey_Pixie.onnx")
d.test()
