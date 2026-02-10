import { useEffect, useState } from "react";
import { getHistory, uploadCSV, login, logout } from "./api";
import "./App.css";
import {downloadReport } from "./api";
import { Doughnut, Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale, LinearScale, ArcElement, PointElement, LineElement,
  Tooltip, Legend
} from "chart.js";

ChartJS.register(
  CategoryScale, LinearScale, ArcElement, PointElement, LineElement, Tooltip, Legend
);

function numOrDash(x) {
  if (x === null || x === undefined) return "-";
  if (Number.isFinite(x)) return Math.round(x * 100) / 100;
  return x;
}

function isLoggedIn() {
  return !!localStorage.getItem("access_token");
}

export default function App() {

  /* ---------------- AUTH STATE ---------------- */
  const [authed, setAuthed] = useState(isLoggedIn());
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  /* ---------------- DASHBOARD STATE ---------------- */
  const [history, setHistory] = useState([]);
  const [err, setErr] = useState("");
  const [msg, setMsg] = useState("");
  const [uploading, setUploading] = useState(false);

  /* ---------------- LOAD DATA ---------------- */
  async function loadHistory() {
    try {
      setErr("");
      const data = await getHistory();
      setHistory(data);
    } catch {
      setErr("Unauthorized or failed to load history");
    }
  }

  async function handleDownloadReport() {
    try {
      setErr("");
      const blob = await downloadReport();
      const url = window.URL.createObjectURL(blob);

      const a = document.createElement("a");
      a.href = url;
      a.download = "report.pdf";
      a.click();

      window.URL.revokeObjectURL(url);
    } catch (e) {
      setErr(e?.response?.data?.error || "Report download failed");
    }
  }


  useEffect(() => {
    if (authed) loadHistory();
  }, [authed]);

  /* ---------------- LOGIN ---------------- */
  async function handleLogin() {
    if (!username || !password) {
      setErr("Enter username & password");
      return;
    }

    try {
      setErr("");
      await login(username, password);
      setAuthed(true);
      setMsg("Logged in ✓");
    } catch {
      setErr("Login failed");
    }
  }

  function handleLogout() {
    logout();
    setAuthed(false);
    setHistory([]);
    setMsg("");
    setErr("");
  }

  /* ---------------- UPLOAD ---------------- */
  async function handleUpload(selectedFile) {
    if (!selectedFile) {
      setErr("Please select a CSV file");
      return;
    }

    try {
      setUploading(true);
      setErr("");
      setMsg("");

      await uploadCSV(selectedFile);

      setMsg("File uploaded successfully ✓");
      document.getElementById("fileInput").value = "";

      await loadHistory();
    } catch {
      setErr("Upload failed");
    } finally {
      setUploading(false);
    }
  }

  const latest = history[0];

  /* ---------------- LOGIN PAGE ---------------- */
  if (!authed) {
    return (
      <div className="container" style={{ maxWidth: 360, margin: "auto" }}>
        <h1 className="title">Login</h1>

        {err && <div className="alert error">{err}</div>}

        <input
          className="inputFile"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

        <input
          className="inputFile"
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button className="btn" onClick={handleLogin} style={{ marginTop: 10 }}>
          Login
        </button>
      </div>
    );
  }

  /* ---------------- DASHBOARD PAGE ---------------- */
  return (
    <div className="container">

      <div className="header">
        <h1 className="title">CSV Dashboard</h1>

        <div className="actions">
          <button
            onClick={handleLogout}
            className="btn-logout"
          >
            Logout
          </button>

          <label className="inputFile">
            <input
              id="fileInput"
              type="file"
              accept=".csv"
              onChange={(e) => {
                const selectedFile = e.target.files[0];
                if (selectedFile) {
                  handleUpload(selectedFile);
                }
              }}
              disabled={uploading}
            />
            {uploading ? "Uploading..." : ""}
          </label>

          <button className="btn" onClick={handleDownloadReport} disabled={uploading}>
            Download Report
          </button>

        </div>
      </div>

      {err && <div className="alert error">{err}</div>}
      {msg && <div className="alert success">{msg}</div>}

      {/* ---------- CARDS ---------- */}
      <div className="grid" style={{ marginTop: 14 }}>

        <div className="card">
          <div className="sectionTitle">Latest Summary</div>

          <div className="kpis">
            <div className="kpi">
              <div className="kpiLabel">Total</div>
              <div className="kpiValue">{numOrDash(latest?.summary?.total_equipment)}</div>
            </div>
            <div className="kpi">
              <div className="kpiLabel">Flow</div>
              <div className="kpiValue">{numOrDash(latest?.summary?.avg_flowrate)}</div>
            </div>
            <div className="kpi">
              <div className="kpiLabel">Pressure</div>
              <div className="kpiValue">{numOrDash(latest?.summary?.avg_pressure)}</div>
            </div>
            <div className="kpi">
              <div className="kpiLabel">Temp</div>
              <div className="kpiValue">{numOrDash(latest?.summary?.avg_temperature)}</div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="sectionTitle">Last 5 Uploads</div>
          <div className="list">
            {history.map((item) => (
              <div className="item" key={item.id}>
                <b>{item.filename}</b> – {item.uploaded_at}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ---------- CHARTS ---------- */}
      <div className="grid" style={{ marginTop: 14 }}>

        <div className="card">
          <Doughnut
            data={{
              labels: Object.keys(latest?.summary?.type_distribution || {}),
              datasets: [{
                data: Object.values(latest?.summary?.type_distribution || {}),
                backgroundColor: Object.keys(latest?.summary?.type_distribution || {}).map((type, index) => {
                  const colors = {
                    'Pump': '#06b6d4',        // Cyan
                    'Condenser': '#10b981',   // Emerald
                    'Compressor': '#a78bfa',  // Purple
                    'Valve': '#fb923c',       // Orange
                    'HeatExchanger': '#537046' // Pink
                  };
                  return colors[type] || ['#06b6d4', '#10b981', '#a78bfa', '#fb923c', '#ec4899', '#14b8a6', '#f472b6'][index % 7];
                }),
                borderColor: Object.keys(latest?.summary?.type_distribution || {}).map((type, index) => {
                  const colors = {
                    'Pump': '#22d3ee',
                    'Condenser': '#34d399',
                    'Compressor': '#c4b5fd',
                    'Valve': '#fdba74',
                    'HeatExchanger': '#537046'
                  };
                  return colors[type] || ['#22d3ee', '#34d399', '#c4b5fd', '#fdba74', '#f472b6', '#2dd4bf', '#f9a8d4'][index % 7];
                }),
                borderWidth: 2,
                hoverOffset: 15
              }]
            }}
            options={{
              animation: {
                duration: 1800,
                easing: 'easeInOutQuart',
                animateRotate: true,
                animateScale: true
              },
              plugins: {
                legend: {
                  display: true,
                  position: 'bottom',
                  labels: {
                    color: '#e0f2fe',
                    font: {
                      size: 13,
                      weight: 600
                    },
                    padding: 15,
                    usePointStyle: true,
                    pointStyle: 'circle'
                  }
                },
                tooltip: {
                  backgroundColor: 'rgba(10, 15, 20, 0.9)',
                  titleColor: '#22d3ee',
                  bodyColor: '#e0f2fe',
                  borderColor: '#06b6d4',
                  borderWidth: 1,
                  padding: 12,
                  displayColors: true,
                  boxPadding: 6
                }
              },
              cutout: '65%',
              radius: '90%'
            }}
          />
        </div>

        <div className="card">
          <Line
            data={{
              labels: history.map((_,i)=>`#${i+1}`),
              datasets:[
                {
                  label:"Flow Rate",
                  data:history.map(h=>h.summary?.avg_flowrate),
                  borderColor:"#06b6d4",
                  backgroundColor: "rgba(6, 182, 212, 0.15)",
                  tension:0.4,
                  fill: true,
                  pointBackgroundColor: "#22d3ee",
                  pointBorderColor: "#fff",
                  pointBorderWidth: 2,
                  pointRadius: 5,
                  pointHoverRadius: 7,
                  pointHoverBackgroundColor: "#06b6d4",
                  pointHoverBorderColor: "#fff",
                  pointHoverBorderWidth: 3,
                  borderWidth: 3
                }
              ]
            }}
            options={{
              animation: {
                duration: 2000,
                easing: 'easeInOutQuart',
                delay: (context) => {
                  if (context.type !== 'data') return 0;
                  return context.dataIndex * 100;
                }
              },
              plugins: {
                legend: {
                  display: true,
                  labels: {
                    color: '#e0f2fe',
                    font: {
                      size: 14,
                      weight: 600
                    },
                    usePointStyle: true,
                    pointStyle: 'circle'
                  }
                },
                tooltip: {
                  backgroundColor: 'rgba(10, 15, 20, 0.9)',
                  titleColor: '#22d3ee',
                  bodyColor: '#e0f2fe',
                  borderColor: '#06b6d4',
                  borderWidth: 1,
                  padding: 12
                }
              },
              scales: {
                y: {
                  beginAtZero: true,
                  grid: {
                    color: 'rgba(6, 182, 212, 0.1)',
                    lineWidth: 1
                  },
                  ticks: {
                    color: '#94a3b8',
                    font: {
                      size: 12
                    }
                  }
                },
                x: {
                  grid: {
                    display: false
                  },
                  ticks: {
                    color: '#94a3b8',
                    font: {
                      size: 12
                    }
                  }
                }
              },
              interaction: {
                intersect: false,
                mode: 'index'
              }
            }}
          />
        </div>
      </div>
    </div>
  );
}