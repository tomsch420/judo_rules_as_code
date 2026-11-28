## Plan
- Rules: RefereeingRule members for Art. 11.1, 12.2, 12.3, 17, 4 (cancellation), verbatim.
- contest/event.py: announcements (frozen dataclasses), Score/Shido as expressed opinions, Cancellation.
- contest/timeline.py: standing events (EQL), contest time, osaekomi time, each naming its rules; exceptions for out-of-order announcements and osaekomi across sono-mama.
- Tests first: built timelines per behaviour, plus an object-relational round trip.

## Done
- Bootstrap: branch, draft PR #5, item recorded as in progress.
- Owner decided: tests build their timelines; a blocked follow-up asks for a real contest transcribed from video.

## Next
- Write the failing tests, then the rules, events and timeline.
