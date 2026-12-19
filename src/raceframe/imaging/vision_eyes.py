"""Adaptador experimental. Solo evidencia local, sin conservar rostros."""

import io
import platform
from importlib.metadata import version


class VisionEyes:
    def __init__(self):
        import Foundation
        import Vision

        self.vn = Vision
        self.ns = Foundation
        self.version = f"Vision-{version('pyobjc-framework-Vision')}-{platform.mac_ver()[0]}-v3"

    def __call__(self, image, box):
        import objc

        with objc.autorelease_pool():
            return self.measure(image, box)

    def review(self, image, box):
        """La asimetría de párpados solo permite sugerir una revisión."""
        import objc

        with objc.autorelease_pool():
            return self.measure(image, box, review=True)

    def measure(self, image, box, review=False):
        if box.width < 65 or box.height < 110:
            return "hidden"
        for fraction in (0.48, 0.65, 0.80):
            result = (
                self.measure_region(image, box, fraction, review=True)
                if review
                else self.measure_region(image, box, fraction)
            )
            if result is not None:
                return result
        return "hidden"

    def measure_region(self, image, box, fraction, *, review=False):
        region = image.crop(
            (round(box.x1), round(box.y1), round(box.x2), round(box.y1 + box.height * fraction))
        )
        region.thumbnail((720, 720))
        buf = io.BytesIO()
        region.save(buf, format="PNG")
        raw = buf.getvalue()
        data = self.ns.NSData.dataWithBytes_length_(raw, len(raw))
        request = self.vn.VNDetectFaceLandmarksRequest.alloc().init()
        request.setUsesCPUOnly_(True)
        handler = self.vn.VNImageRequestHandler.alloc().initWithData_options_(
            data, self.ns.NSDictionary.dictionary()
        )
        ok, error = handler.performRequests_error_([request], None)
        if not ok:
            raise RuntimeError(str(error))
        faces = request.results()
        if not faces:
            return None
        if len(faces) != 1:
            return "hidden"
        face = faces[0]
        landmarks = face.landmarks()
        if (
            not landmarks
            or abs(float(face.roll() or 0)) > 0.22
            or abs(float(face.yaw() or 0)) > 0.35
        ):
            return "hidden"
        ratios = []
        for eye in (landmarks.leftEye(), landmarks.rightEye()):
            if not eye or eye.pointCount() < 5:
                return "hidden"
            points = eye.pointsInImageOfSize_(region.size)
            xs = [points[i].x for i in range(eye.pointCount())]
            ys = [points[i].y for i in range(eye.pointCount())]
            width = max(xs) - min(xs)
            if width < 12:
                return "hidden"
            ratios.append((max(ys) - min(ys)) / width)
        if min(ratios) > 0.23:
            return "open"
        if max(ratios) < 0.09:
            return "closed"
        if review and min(ratios) < 0.10 and max(ratios) < 0.24:
            return "possible"
        return "uncertain"
