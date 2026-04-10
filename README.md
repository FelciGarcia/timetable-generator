# 🎓 Distributed Timetable Generator System

## 📋 Project Overview
A microservices-based university scheduling system that automatically generates conflict-free class timetables using intelligent algorithms.

## 🏗️ Architecture

### **🔐 Authentication Service (Port 9990)**
- JWT token generation and validation
- Role-based access control (Admin/Faculty/Student)
- User management and authentication

### **📅 Timetable Service (Port 9991)**
- AI-powered timetable generation
- Conflict-free scheduling algorithm
- Multi-day schedule management

### **📊 Analytics Service (Port 9992)**
- Teacher workload analysis
- Room utilization metrics
- Performance statistics

## 🎨 Frontend Features
- **Beautiful UI** with vibrant coral & teal color theme
- **Glassmorphism design** with modern animations
- **Responsive layout** for all devices
- **JWT authentication** with role-based access

## 🚀 Quick Start

### **Local Development**
```bash
# Clone repository
git clone <repository-url>
cd timetableDC

# Start all services
python start_services.py

# Access frontend
open auth.html
```

### **Service URLs**
- **🔐 Auth Service**: `http://127.0.0.1:9990/docs`
- **📅 Timetable Service**: `http://127.0.0.1:9991/docs`
- **📊 Analytics Service**: `http://127.0.0.1:9992/docs`

### **Frontend Pages**
- **🔐 Login**: `file:///C:/Users/Lenovo/Desktop/timetableDC/auth.html`
- **📅 Dashboard**: `file:///C:/Users/Lenovo/Desktop/timetableDC/timetable.html`
- **📊 Analytics**: `file:///C:/Users/Lenovo/Desktop/timetableDC/analytics.html`

## 🔐 Default Credentials
- **Admin**: `admin/admin`
- **Faculty**: `faculty1/faculty`
- **Student**: `student1/student`

## 🛠️ Technology Stack
- **Backend**: Python 3.12, FastAPI, Uvicorn
- **Frontend**: HTML5, CSS3, JavaScript ES6
- **Authentication**: JWT tokens
- **Design**: Glassmorphism with vibrant gradients
- **Charts**: Chart.js for analytics

## 📦 Dependencies
```bash
pip install fastapi uvicorn python-multipart
```

## 🎯 Key Features
- **⚡ AI-Powered Scheduling**: Intelligent conflict resolution
- **🔒 Secure Authentication**: JWT-based role management
- **📊 Real-time Analytics**: Workload and utilization metrics
- **🎨 Modern UI**: Vibrant colors with smooth animations
- **📱 Responsive Design**: Works on all devices
- **🔄 Live Updates**: Real-time data synchronization

## 🧪 Development Phases

### **Phase 1: Source Code and Version Control** ✅
- Git repository setup
- Version control implementation
- Branching strategy

### **Phase 2: Containerization** 🔄
- Docker container creation
- Multi-service orchestration
- Environment configuration

### **Phase 3: Infrastructure Provisioning (IaC)** ⏳
- Cloud infrastructure setup
- Auto-scaling configuration
- Monitoring integration

### **Phase 4: Configuration Management** ⏳
- Environment variables
- Secret management
- Configuration validation

### **Phase 5: CI/CD Pipeline** ⏳
- Automated testing
- Continuous deployment
- Integration pipelines

### **Phase 6: Deployment and Validation** ⏳
- Production deployment
- Health monitoring
- Performance validation

### **Phase 7: Documentation & Submission** ⏳
- Complete documentation
- Project submission
- Final validation

## 🎨 Color Theme
- **Primary Coral**: `#FF6B6B`
- **Teal Green**: `#4ECDC4`
- **Orange Accent**: `#D85A30`
- **Purple Tones**: `#6B46C1`, `#993C1D`
- **Glass Effects**: Backdrop blur and transparency

## 📞 Support
- **Issues**: Report via repository issues
- **Documentation**: Check README and inline comments
- **Status**: Monitor service health endpoints

## 📄 License
MIT License - See LICENSE file for details
