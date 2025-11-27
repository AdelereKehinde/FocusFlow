# 📝 FocusFlow — Smart Personal Task Manager

FocusFlow is a modern, animated and secure task management web application built with **FastAPI, SQLite, HTML, CSS & JavaScript**.  
It allows the owner to create, edit, filter and complete tasks, while visitors can only view them **in real-time**, ensuring privacy plus live sharing.

---

## 🚀 Features

✔️ Create, edit, delete tasks  
✔️ Mark tasks as completed or pending  
✔️ Search + advanced filtering (Done / Pending / By Date)  
✔️ Modern UI with smooth animated design  
✔️ Secure single-admin system (only you can make changes)  
✔️ Public viewers can only **read tasks** (no changes)  
✔️ Local database storage using SQLite  
✔️ Server-side rendering using FastAPI + Jinja2 templates  
✔️ Responsive layout for phone & desktop users

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| FastAPI | Backend framework |
| SQLite | Local database |
| Jinja2 | Template Rendering |
| JavaScript | Frontend behavior |
| CSS (animations) | Styling & transitions |
| Passlib (bcrypt) | Admin authentication |

---

## 📁 Folder Structure

FocusFlow/
│── main.py
│── db_init.py
│── database.db (created automatically)
│── requirements.txt
│── templates/
│ ├── base.html
│ ├── index.html
│ └── login.html
│── static/
│ ├── style.css
│ ├── script.js
│ └── favicon.ico
│── screenshots/ (Optional)

yaml
Copy code

---

## 📸 Screenshots

> Add screenshots to the `screenshots/` folder and paste their previews below:



yaml
Copy code

---

## ⚙️ Installation Guide

### 🔧 Prerequisites
- Git installed
- Python 3.10 or later

---

### 📥 Clone the Project

```bash
git clone <repository-url>
cd FocusFlow
🧱 Create a Virtual Environment
bash
Copy code
python -m venv venv
Activate
bash
Copy code
venv\Scripts\activate   # Windows
source venv/bin/activate   # Linux/Mac
📦 Install Dependencies
bash
Copy code
pip install -r requirements.txt
🗄️ Initialize Database
bash
Copy code
python db_init.py
This setups up admin login + creates database.

▶️ Run the Server
bash
Copy code
uvicorn main:app --reload
📌 Open in your browser:

cpp
Copy code
http://127.0.0.1:8000/
🌐 Deployment Notes (Render)
When deploying to Render, set your Start Command as:

nginx
Copy code
uvicorn main:app --host 0.0.0.0 --port $PORT
SQLite will reset when you redeploy.
To keep your admin credentials safe, re-run db_init.py locally before pushing updates.

🔐 Admin Login
Field	Value
Username	The admin you set in db_init.py
Password	The password you created in db_init.py

Only you (admin) can create, edit, delete or mark tasks.

🤝 Contributions
Want to add dark mode, themes or real-time web sockets?
Pull requests and suggestions are welcome!

📄 License
MIT License © 2025 FocusFlow

Stay organized. Stay sharp. Stay focused with FocusFlow. 🧠✨

yaml
Copy code

---

### 🎁 Bonus (Optional)
If you want, I can also create:

🌙 **Dark Mode UI**  
📱 **Mobile App Version (Flutter or React Native)**  
🌍 **Public Landing Page for FocusFlow**

Just reply: **“Yes, I want extra upgrades”** 😄🔥