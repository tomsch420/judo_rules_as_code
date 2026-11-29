## Plan
- Convert the YOLO11 weights of Santos et al. to ONNX on neem-4, in a throwaway environment
- `video` subpackage: the contest recording and its frames (opencv), the detected person, the detection model interface and its onnxruntime implementation, the person detector
- Tests: frame reading on a generated video; detection with mocked model output on a committed CC BY still
- Run the real detector on neem-4 over the Commons contest and report what it finds

## Done
- Branch, draft PR #9, plan item recorded in progress with the widened notes

## Next
- ONNX conversion on neem-4; then tests first
