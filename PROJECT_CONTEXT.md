# PROJECT_CONTEXT.md

## Project Name

LAN Monitoring System

## Current Stack

* Python
* Django
* SQLite
* HTML/CSS/JavaScript
* vis-network
* Chart.js
* Git + GitHub

---

# Current System Status

## ✅ Core Features Completed

### Network Discovery

* Scan subnet for active devices
* Detect IP addresses
* Save devices in database

### Device Identification

* MAC address detection using ARP
* Router detection using default gateway
* Device type classification (router / host)
* Online status handling

### Topology Engine

* Build logical star topology
* Router as central node
* Store graph edges in database

### Visualization

* Interactive topology graph page
* Router node highlighted
* Hosts linked to router

### Dashboard System

* Professional dark UI
* Sidebar navigation
* Statistic cards
* Device count metrics
* Pie chart visualization
* Device searchable table
* Auto refresh dashboard

### Device Management

* Clickable device rows
* Device detail page
* Connection count
* Device metadata display

### Live Operations

* Scan Network button
* Rebuild topology after scan
* Live dashboard updates

### DevOps / Version Control

* Git initialized
* GitHub repository connected
* Backup ready

---

# Current URLs

/                     Dashboard
/topology/graph/      Network graph
/device/<id>/         Device detail
/scan/                Run scan
/admin/               Django admin

---

# Current Architecture

Scanner Layer
→ Discovery + identification

Database Layer
→ Devices + Connections + Metrics

Graph Layer
→ Topology inference

UI Layer
→ Dashboard + Graph + Detail pages

---

# Next Planned Phases

## Phase 7.7

* Success messages
* Loading spinner after scan

## Phase 8

* Live monitoring
* Ping latency
* Auto scheduled scans
* Offline alerts

## Phase 9

* Analytics
* Charts
* Centrality metrics
* Suspicious node detection

## Phase 10

* AI features
* Failure prediction
* Optimization recommendations

---

# Viva Summary Line

Built a graph-based LAN monitoring platform using Django and Python that performs discovery, classification, topology inference, live scanning, and dashboard visualization.
