from raceframe.core.culling.analysis import analyze


def analysis_job(source, weights, config, factory, use_eyes, suggestions=False):
    def run(progress, record, cancel):
        from raceframe.core.detection import YoloDetector

        detector = (factory or YoloDetector)(weights, config)
        eyes = None
        if use_eyes:
            try:
                from raceframe.imaging.vision_eyes import VisionEyes

                eyes = VisionEyes()
            except (ImportError, RuntimeError, LookupError):
                pass
        return analyze(
            source,
            detector,
            cancel,
            progress,
            eyes=eyes,
            suggestions=suggestions,
            recursive=config.recursive,
            phase=lambda *args: record(args),
        )

    return run
