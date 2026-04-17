# PROJECT_CONTEXT.md

## Project Name

LAN Monitoring System

## Tech Stack

* Python 3.14
* Django
* SQLite (current development database)
* HTML / CSS / JavaScript
* vis-network (topology visualization)

## Project Goal

Build a LAN monitoring and topology visualization system that can:

1. Discover active devices on a local network
2. Store device information in database
3. Detect router/default gateway
4. Identify MAC addresses using ARP table
5. Build logical topology graph
6. Visualize network structure in browser

## Current Progress Status

### ✅ Completed

## 1. Django Environment Setup

* Virtual environment configured
* Django installed
* Project created successfully
* Server runs without errors

## 2. Apps Created

* network
* topology
* monitoring
* dashboard

## 3. Database Models Created

### network app

* Device
* ScanResult

### topology app

* Connection

### monitoring app

* Metrics

## 4. Device Discovery Engine

Implemented in:

network/scanner.py

Features:

* Ping subnet hosts
* Detect active IP addresses
* Save devices into database
* Mark device online/offline

## 5. MAC Address Detection

Using Windows:

arp -a

Implemented:

* Parse ARP table
* Match IP to MAC
* Save MAC address in Device model

## 6. Router Detection

Implemented using:

ipconfig

Logic:

* Read default gateway
* Match gateway IP with known device
* Set device_type = router

## 7. Topology Builder

Implemented in:

topology/builder.py

Logic:

* Router as central node
* Build star topology
* Create connections to hosts

## 8. Visualization

URL:

/topology/graph/

Implemented:

* vis-network graph
* Red node = Router
* Blue nodes = Hosts
* Interactive force graph

## Current Working Example

Router:
192.168.0.1

Hosts:
192.168.0.179
192.168.0.196
192.168.0.198

## Architecture

Scanner Layer
→ Detect devices

Identification Layer
→ Router / MAC / Status

Graph Layer
→ Nodes + Edges

Visualization Layer
→ Browser Graph UI

## Important Notes

Current topology is heuristic based:
Router connected to all hosts.

This is acceptable for academic LAN monitoring systems.

## Next Recommended Development Phases

1. Dashboard UI
2. Live monitoring
3. Auto refresh scans
4. Alerts
5. Analytics
6. Export reports
7. User authentication roles
8. Production deployment
