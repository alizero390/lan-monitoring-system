# 🌐 LAN Monitoring System

A professional network monitoring and visualization platform built with Django.  
Designed to scan, analyze, and visualize LAN environments with real-time insights and future AI-driven intelligence.

---

## 🚀 Version

**Current Release:** v1.0.1

---

## 🖥️ Tech Stack

- Python (Django)
- SQLite
- HTML / CSS / JavaScript
- Chart.js
- vis-network
- Windows Environment
- Git (Version Control)

---

## ⚡ Core Features (v1.0.1)

### 🔍 Network Discovery
- LAN subnet scanning
- Active device detection (Ping-based)
- MAC address detection (ARP)
- Automatic router detection
- Device classification (Router / Host)

---

### 📊 Dashboard
- Total devices overview
- Router & host statistics
- Connection count
- Search functionality
- Auto-refresh system
- Device detail pages

---

### 🌐 Network Topology
- Interactive graph (vis-network)
- Node-based device mapping
- Connection visualization
- Improved styling (v1.0.1)
- Smooth physics layout

---

### 📁 Reports
- 📄 Export CSV (Excel-ready)
- 🧾 Export PDF (formatted report)
- Timestamped reporting

---

### 🎨 UI / UX
- Dark professional theme
- Animated cards
- Loading spinner during scans
- Success / error notifications
- Responsive layout
- Clean table UI

---

## 🧠 Upcoming Features (Roadmap)

### ⚙️ Monitoring Engine
- Scheduled automatic scans
- Ping latency monitoring
- Online/offline status tracking
- Device uptime logs
- Historical monitoring records
- Alerts when device goes offline

---

### 📈 Advanced Analytics Dashboard
- Network activity charts & trends
- Graph centrality metrics
- Important node detection
- Isolated node detection
- Security analytics
- Suspicious device detection

---

### 🤖 AI-Powered Intelligence (Future Vision)
- AI anomaly detection
- Predict device failures
- Predict network downtime
- Smart recommendations engine
- AI assistant panel
- Natural language network summaries

---
## 🧱 Architecture Overview

Django Apps:

network → scanning, device discovery
topology → connection mapping, graph
dashboard → UI, stats, reporting
monitoring → (future real-time tracking)


---

## ▶️ Installation & Run

```bash
# Clone repository
git clone <your-repo-url>

# Navigate into project
cd lan-monitoring-system

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver

# Access
Dashboard: http://127.0.0.1:8000/
Topology: http://127.0.0.1:8000/topology/

# Project Structure
core/
dashboard/
network/
topology/
monitoring/
templates/
static/

# Current Limitations
No authentication system yet
No historical scan storage
No vendor detection (planned next)
No real-time WebSocket updates

# Next Development Phase
v1.1.0 Focus:
Vendor Detection (MAC → Brand)
Offline Device Tracking
Scan History Logs

# 👨‍💻 Author
Developed as a scalable network monitoring solution using Django.
# ⭐ Future Scope
Docker deployment
Windows EXE build
Multi-user system
REST API integration
Cloud monitoring support

# 📜 License
This project is for educational and development purposes.

