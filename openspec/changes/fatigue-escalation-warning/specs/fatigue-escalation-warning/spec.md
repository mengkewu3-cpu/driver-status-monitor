# fatigue-escalation-warning

## ADDED Requirements

### Requirement: Fatigue Level Calculation
The system SHALL compute a fatigue level (L0-L3) based on yawn, drowsy, and head_drop events occurring within a 5-minute sliding window.

### Requirement: Level Escalation Logic
The system SHALL apply the following escalation rules in order:
- **L3 (Critical)**: Triggered when head_drop count >= 1 within the window, OR drowsy count >= 3 within the window
- **L2 (Moderate)**: Triggered when drowsy count >= 2 within the window, OR combined yawn+drowsy >= 4 within the window
- **L1 (Mild)**: Triggered when yawn count >= 2 within the window
- **L0 (Safe)**: Triggered when no fatigue events exceed the above thresholds

#### Scenario: L3 triggered by head_drop
- **WHEN** a head_drop detection is received and head_drop count >= 1 in the window
- **THEN** fatigue level SHALL be set to L3

#### Scenario: L3 triggered by consecutive drowsy
- **WHEN** three drowsy detections are received within the window without clearing
- **THEN** fatigue level SHALL be set to L3

#### Scenario: L2 triggered by multiple drowsy
- **WHEN** two drowsy detections are received within the window
- **THEN** fatigue level SHALL be set to L2

#### Scenario: L2 triggered by combined events
- **WHEN** yawn+drowsy combined count reaches 4 within the window
- **THEN** fatigue level SHALL be set to L2

#### Scenario: L1 triggered by yawn
- **WHEN** two yawn detections are received within the window
- **THEN** fatigue level SHALL be set to L1

#### Scenario: L0 after window expires
- **WHEN** no fatigue events have been detected for 5 minutes
- **THEN** fatigue level SHALL automatically return to L0

### Requirement: Sliding Window Behavior
The system SHALL maintain a 5-minute sliding window. Events older than 5 minutes SHALL be pruned automatically before each level calculation.

#### Scenario: Old events pruned
- **WHEN** computeLevel() is called and events older than 5 minutes exist
- **THEN** those events SHALL be removed from the window before calculation

### Requirement: Cooldown Per Level
The system SHALL enforce a 60-second cooldown per fatigue level. A higher severity alert SHALL NOT be suppressed by a lower level's cooldown.

#### Scenario: L1 cooldown prevents duplicate L1 alert
- **WHEN** L1 is triggered and L1 was already triggered within the last 60 seconds
- **THEN** shouldAlert SHALL return false for L1

#### Scenario: L2 triggers despite L1 cooldown
- **WHEN** level escalates from L1 to L2, but L1 cooldown is still active
- **THEN** shouldAlert SHALL return true for L2

### Requirement: Class Name Normalization
The system SHALL normalize `'head drop'` (with space) to `'head_drop'` (underscore) before processing.

#### Scenario: Head drop with space normalized
- **WHEN** a detection with class_name `'head drop'` is received
- **THEN** it SHALL be stored and counted as `'head_drop'`

### Requirement: Reset on Monitor Stop
The system SHALL reset all event counts and fatigue level to L0 when the monitoring session is stopped.

#### Scenario: State cleared on stop
- **WHEN** handleStop() is called or cleanup() is invoked
- **THEN** fatigue level SHALL be reset to L0 and all event counts SHALL be cleared

### Requirement: Fatigue Level UI Display
The system SHALL display the current fatigue level via a four-segment progress bar and event counters for yawn, drowsy, and head_drop within the current window.

#### Scenario: Progress bar reflects current level
- **WHEN** fatigue level is L2
- **THEN** the first two segments SHALL be filled with L1 and L2 colors respectively, and the current level segment SHALL pulse

#### Scenario: Event counters visible
- **WHEN** the user is viewing the monitoring panel
- **THEN** the counts of yawn, drowsy, and head_drop within the window SHALL be visible

### Requirement: L3 Full-Screen Pulse Overlay
The system SHALL display a full-screen red pulsing overlay when fatigue level reaches L3.

#### Scenario: L3 triggers red pulse
- **WHEN** fatigue level becomes L3 and monitoring is running
- **THEN** a red overlay with opacity animation SHALL cover the video area

### Requirement: Warning Text for L2 and L3
The system SHALL display a contextual warning message when fatigue level is L2 or L3.

#### Scenario: L2 warning displayed
- **WHEN** fatigue level reaches L2
- **THEN** a warning message SHALL appear below the progress bar

#### Scenario: L3 warning displayed
- **WHEN** fatigue level reaches L3
- **THEN** a critical warning message SHALL appear with enhanced styling

### Requirement: Voice Alert Integration
The system SHALL return `shouldAlert: true` when a new level >= L1 is reached after the cooldown period, allowing the caller to trigger voice announcements.

#### Scenario: Voice alert fires on new L1
- **WHEN** L1 is reached for the first time (or after L1 cooldown)
- **THEN** pushDetections SHALL return `{ level: 1, shouldAlert: true }`

#### Scenario: Voice alert suppressed by cooldown
- **WHEN** L1 cooldown is still active but level is still L1
- **THEN** pushDetections SHALL return `{ level: 1, shouldAlert: false }`
