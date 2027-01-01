from krita import Krita
from .plugin import SVGAnimator
Krita.instance().addExtension(SVGAnimator(Krita.instance()))
