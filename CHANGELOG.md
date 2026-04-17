# CHANGELOG.md

## Version 0.1.0

### Initial Setup

* Created Django project
* Configured virtual environment
* Added core apps

### Models Added

* Device
* ScanResult
* Metrics
* Connection

### Scanner Engine

* Added subnet scanning
* Ping active hosts
* Store devices in DB

### MAC Detection

* Integrated ARP parsing
* Saved MAC addresses

### Router Detection

* Added default gateway identification

### Topology

* Added graph connection builder
* Star topology generation

### Visualization

* Added vis-network frontend graph

### Debugging Completed

* Fixed Django environment issues
* Fixed model migrations
* Fixed router save issue
* Fixed admin display mismatch
