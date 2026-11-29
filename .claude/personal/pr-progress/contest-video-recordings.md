## Plan
- Pick the contest's own referee and two athletes out of everyone the detector finds
- Decide whether the object-relational mapping should map the video classes

## Done
- `video` subpackage: recording and frames, person detector, ONNX model; tests (9 pass on neem-4 with the real nano and small exports, real-model tests skipped in CI)
- YOLO11 weights of Santos et al. converted to ONNX on neem-4; detector run over the Commons contest: one of each role in 217 of 402 frames

## Next
- The user's review of PR #9; the selection of the contest's own people
