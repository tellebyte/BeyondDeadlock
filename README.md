
# 🔷 BEYOND DEADLOCK

<p align="center">
  <strong>DEADLOCK AVOIDANCE: BANKER'S ALGORITHM SIMULATOR</strong>
  <br>
  <sub>PT Final Project • Group 3 • Topic 5</sub>
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&duration=3000&pause=1000&color=2563EB&center=true&vCenter=true&width=650&lines=Understand+deadlock+avoidance.;Explore+safe+and+unsafe+states.;Check+every+allocation+before+it+can+deadlock." alt="Typing SVG">
</p>

<p align="center">
  <strong>CHECK EVERY ALLOCATION BEFORE IT CAN DEADLOCK.</strong>
  <br>
  A visual learning tool for understanding the Banker's Algorithm and resource allocation.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Tkinter-2563EB?style=for-the-badge&logo=windowsterminal&logoColor=white">
  <img src="https://img.shields.io/badge/Algorithm-Banker's-0D9488?style=for-the-badge">
  <img src="https://img.shields.io/badge/Platform-Desktop-64748B?style=for-the-badge">
</p>

<p align="center">
  <a href="#-about-the-project">About</a> •
  <a href="#-what-you-can-explore">Features</a> •
  <a href="#-sample-inputs">Sample Inputs</a> •
  <a href="#-how-it-works">Algorithm</a> •
  <a href="#-project-structure">Structure</a> •
  <a href="#-getting-started">Installation</a> •
  <a href="#-the-team">Team</a>
</p>

---

<p align="center">
  <strong>🔷 LEARN THE ALGORITHM. TEST THE SYSTEM. UNDERSTAND DEADLOCK AVOIDANCE.</strong>
</p>

## 🌐 About the Project

Have you ever wondered how an operating system decides whether to grant or delay a resource request?

When multiple processes compete for limited resources, granting every request immediately can lead to an unsafe system state. This is where the **Banker's Algorithm** becomes useful.

**BEYOND DEADLOCK** is a Python-based desktop application developed to demonstrate how the Banker's Algorithm evaluates resource allocation and determines whether a system is in a safe or unsafe state.

The application allows users to enter their own system values, explore predefined sample inputs, follow the safety algorithm step by step, and evaluate resource requests.

Rather than displaying only the final answer, BEYOND DEADLOCK makes the decision-making process visible and easier to understand.

<p align="center">
  <strong>Because avoiding deadlock starts with checking every allocation.</strong>
</p>

---

## ✨ What You Can Explore

BEYOND DEADLOCK brings together different learning and simulation features in one desktop application.

| Feature | Description |
|---|---|
| 🏠 **Home** | Introduces the application and provides quick access to its main features. |
| 📚 **Concepts** | Explains deadlock, its conditions, and related operating system concepts. |
| ⚙️ **How It Works** | Presents the formulas and step-by-step process of the Banker's Algorithm. |
| 🧮 **Safety Simulator** | Allows users to enter resource values and determine whether the system is safe or unsafe. |
| 🔄 **Resource Request** | Evaluates whether a process request can be granted without making the system unsafe. |
| 📊 **Dashboard** | Presents a summary of the current simulation and its results. |
| ℹ️ **About** | Provides project information, references, and team details. |

### 🧮 Explore the Safety Simulator

Users can customize the system configuration by entering:

- **Processes** – The number of processes in the system.
- **Resource Types** – The different types of resources available.
- **Total Vector** – The total number of units for each resource type.
- **Allocation Matrix** – The resources currently allocated to each process.
- **Max Matrix** – The maximum resource requirements of each process.

The simulator automatically calculates the remaining Need and Available vectors before performing the safety check.

### 🔄 Test Resource Requests

The Resource Request feature evaluates whether a process can receive additional resources.

Users can choose between:

- **Test Request (no changes)** – Evaluates the request without modifying the current system state.
- **Grant if Safe (commit)** – Applies an approved request and updates the system's Allocation, Need, and Available values.

The Resource Request panel requires a valid safety check, and requests are only enabled when the current system is safe.

---

## 🧪 Sample Inputs

The simulator includes **four predefined sample inputs** to help users explore different system configurations and algorithm outcomes.

| Sample Input | Configuration | Purpose |
|---|---|---|
| Classic textbook 5×3 (safe) | 5 Processes × 3 Resources | Demonstrates the classic Banker's Algorithm example and includes a predefined resource request. |
| Safe state 5×4 | 5 Processes × 4 Resources | Demonstrates a safe state using four resource types. |
| Unsafe state 3×2 | 3 Processes × 2 Resources | Demonstrates how the simulator identifies an unsafe state. |
| Resource request 4×3 | 4 Processes × 3 Resources | Demonstrates resource-request checking using a predefined request from P1. |

**Important:** These samples provide input values only. The simulator computes the actual results using the implemented algorithm. The safety check and resource-request evaluation are separate operations.

---

## 🧠 How It Works

The application implements the Banker's Safety Algorithm and the Resource Request Algorithm.

### 1. Calculate the Need Matrix

The Need Matrix represents the additional resources each process may still require to complete.

```text
Need[i][j] = Max[i][j] - Allocation[i][j]
```

### 2. Calculate Available Resources

The Available vector determines the resource units that are not currently allocated.

```text
Available[j] = Total[j] - sum(Allocation[i][j])
```

### 3. Perform the Safety Algorithm

The simulator follows these steps:

1. Set `Work = Available`.
2. Set every process's `Finish` value to `False`.
3. Find an unfinished process whose Need is less than or equal to Work.
4. If a process can finish, return its allocated resources to Work.
5. Mark that process as finished.
6. Repeat until all processes finish or no eligible process can be found.

### 4. Determine the System State

| Result | Meaning |
|---|---|
| 🟢 **SAFE STATE** | All processes can finish in at least one possible sequence. |
| 🔴 **UNSAFE STATE** | No safe sequence can be found using the current system allocation. |

An unsafe state does not automatically mean that deadlock has already occurred. It means the system cannot guarantee a safe completion sequence.

### 5. Evaluate Resource Requests

For a process request, the simulator checks:

| Check | Condition | Decision |
|---|---|---|
| Maximum Claim | `Request ≤ Need` | Otherwise, DENY |
| Resource Availability | `Request ≤ Available` | Otherwise, WAIT |
| Safety Test | Tentative state remains safe | GRANT if safe; otherwise, WAIT |

If a request is only tested, the original system state remains unchanged. If an approved request is committed, the simulator updates the system values.

---

## 🛠️ Built With

BEYOND DEADLOCK uses Python and Tkinter to provide an interactive desktop simulation.

| Technology | Purpose |
|---|---|
| 🐍 **Python** | Implements the Banker's Algorithm and application logic. |
| 🖥️ **Tkinter** | Builds the graphical user interface. |
| 🎨 **ttk** | Provides themed interface components. |
| 🗂️ **CSV** | Supports exporting the safety trace table. |
| 🐙 **Git & GitHub** | Supports source control and team collaboration. |
| 💻 **Visual Studio Code** | Development and code editing environment. |

---

## 🏗️ Project Structure

The project follows a modular structure that separates the algorithm, data models, interface components, and application pages.

```text
PT_FinalProject_Group3/
│
├── .vscode/
│   └── settings.json
│
├── docs/
│   ├── screenshots/
│   ├── team/
│   │   ├── camss.jpg
│   │   ├── haze.jpg
│   │   ├── istell.jpg
│   │   ├── rodaa.jpg
│   │   └── ronabs.jpg
│   ├── TESTING EVIDENCE.pdf
│   └── USER GUIDE.pdf
│
├── src/
│   ├── images/
│   │
│   ├── pages/
│   │   ├── about.py
│   │   ├── background.py
│   │   ├── base.py
│   │   ├── dashboard.py
│   │   ├── home.py
│   │   ├── how.py
│   │   └── simulator.py
│   │
│   ├── banker_format.py
│   ├── banker_gui.py
│   ├── banker_logic.py
│   ├── banker_models.py
│   ├── main.py
│   ├── theme.py
│   └── vector_utils.py
│
├── .gitignore
├── Notes.txt
└── README.md
```

### 📂 Main Components

| File | Responsibility |
|---|---|
| `main.py` | Application entry point, navigation, and system coordination. |
| `banker_logic.py` | Implements Need, Available, safety checking, and resource-request logic. |
| `banker_models.py` | Defines data structures, system states, and predefined sample inputs. |
| `banker_gui.py` | Contains reusable GUI components and layout utilities. |
| `banker_format.py` | Handles formatting of vectors, matrices, and algorithm results. |
| `vector_utils.py` | Provides vector comparison and arithmetic operations. |
| `theme.py` | Defines application colors, fonts, cards, and buttons. |
| `pages/` | Contains the individual application pages. |

The algorithm and data-model modules are separated from the GUI code, making the core logic easier to maintain and test independently.

---

## 🚀 Getting Started

Want to run BEYOND DEADLOCK on your computer? Follow the instructions below.

### Requirements

Before running the application, make sure you have:

- Python 3.10 or newer
- Visual Studio Code or another Python editor
- Tkinter support
- Git (optional, for cloning the repository)

**Optional dependency:**

```bash
pip install pillow
```

Pillow allows the application to display its `.jpg` images. The application can still run without it, but some images may be skipped.

### 01. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 02. Open the Project Folder

```bash
cd PT_FinalProject_Group3
```

### 03. Run the Application

Execute the following command from the project root directory:

```bash
python src/main.py
```

### 04. Explore the Simulator

Once the application opens:

1. Navigate to the **Simulator** page.
2. Enter your own system values or select a predefined sample input.
3. Click **Load & Run** to load the selected sample and calculate its initial safety result.
4. Review the Initial State, Step-by-Step Walkthrough, and Full Trace Table.
5. Open **Resource Request** to evaluate a predefined or custom request when the system is safe.
6. Use **Export Trace to CSV** to save the safety algorithm's trace.

---

## 📑 Documentation and Testing

Additional project documentation is available in the `docs/` directory.

| Document | Description |
|---|---|
| **USER GUIDE.pdf** | Explains how to navigate and use the application. |
| **TESTING EVIDENCE.pdf** | Contains test cases, expected results, actual results, and supporting screenshots. |
| **screenshots/** | Stores visual evidence of the application and its test cases. |

The project includes testing for different system configurations, including safe states, unsafe states, and resource-request decisions.

---

## 🔮 Future Improvements

BEYOND DEADLOCK can be expanded with additional learning and simulation capabilities, such as:

- More predefined system configurations and test scenarios.
- Additional visualization of resource allocation.
- More detailed algorithm walkthroughs.
- Improved simulation reports and export options.
- Additional learning materials about operating system resource management.

---

## 👥 The Team

BEYOND DEADLOCK is developed by **Group 3** as part of the PT Final Project.

<p align="center">
  <strong>Behind every successful project is a team working toward one goal.</strong>
  <br>
  <sub>Meet the people behind BEYOND DEADLOCK.</sub>
</p>

<table align="center">
  <tr>
    <td align="center">
      <img src="docs/team/camss.jpg" width="150" alt="Team Member 1">
      <br>
      <strong>Team Member 1</strong>
    </td>
    <td align="center">
      <img src="docs/team/haze.jpg" width="150" alt="Team Member 2">
      <br>
      <strong>Team Member 2</strong>
    </td>
    <td align="center">
      <img src="docs/team/istell.jpg" width="150" alt="Team Member 3">
      <br>
      <strong>Team Member 3</strong>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/team/rodaa.jpg" width="150" alt="Team Member 4">
      <br>
      <strong>Team Member 4</strong>
    </td>
    <td align="center">
      <img src="docs/team/ronabs.jpg" width="150" alt="Team Member 5">
      <br>
      <strong>Team Member 5</strong>
    </td>
    <td></td>
  </tr>
</table>

---

## 💙 A Little Appreciation

This project represents our effort to apply operating system concepts through programming, collaboration, and practical experimentation.

We would like to express our gratitude to our instructor and everyone who provided guidance and feedback throughout the development of this project.

Every challenge helped us understand the Banker's Algorithm more deeply and improve our application.

---

<p align="center">
  <strong>THANK YOU FOR EXPLORING BEYOND DEADLOCK!</strong>
  <br><br>
  <sub>Understand the process. Evaluate the request. Keep the system safe.</sub>
  <br><br>
  <strong>CHECK EVERY ALLOCATION BEFORE IT CAN DEADLOCK. 🔷</strong>
  <br><br>
  <sub>© Group 3 • PT Final Project</sub>
</p>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:1E3A8A,50:2563EB,100:60A5FA&height=120&section=footer" width="100%" alt="Blue waving footer">
</p>
