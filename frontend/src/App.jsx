import { useState, useEffect } from "react";
import "./App.css";
import * as XLSX from "xlsx";

function App() {
  const API = "http://localhost:5000";

  const [logged, setLogged] = useState(false);
  const [isAdmin, setIsAdmin] = useState(false);
  const [userData, setUserData] = useState(null);

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [message, setMessage] = useState("");
  const [messageType, setMessageType] = useState("success");

  const [employees, setEmployees] = useState([]);
  const [records, setRecords] = useState([]);
  const [requests, setRequests] = useState([]);

  const [newUser, setNewUser] = useState("");
  const [newPass, setNewPass] = useState("");
  const [search, setSearch] = useState("");

  const [permissionMinutes, setPermissionMinutes] = useState("");

  const [countdown, setCountdown] = useState(null);

  const [liveTime, setLiveTime] = useState(new Date());

  /* ====================== */

  const notify = (text, type = "success") => {
    setMessage(text);
    setMessageType(type);
  };

  const msgClass =
    messageType === "error"
      ? "message-error"
      : messageType === "info"
      ? "message-info"
      : "message-success";

  /* ====================== */
  /* ساعة مباشرة */
  /* ====================== */

  useEffect(() => {
    const timer = setInterval(() => {
      setLiveTime(new Date());
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  /* ====================== */

  const loadEmployees = async () => {
    const res = await fetch(`${API}/employees`);
    const data = await res.json();
    setEmployees(data);
  };

  const loadRecords = async () => {
    const res = await fetch(`${API}/records`);
    const data = await res.json();
    setRecords(data);
  };

  const loadRequests = async () => {
    const res = await fetch(`${API}/requests`);
    const data = await res.json();
    setRequests(data);
  };

  useEffect(() => {
    if (isAdmin) {
      loadEmployees();
      loadRecords();
      loadRequests();
    }
  }, [isAdmin]);

  /* ====================== */
  /* عداد */
  /* ====================== */

  useEffect(() => {
    let timer;

    if (countdown > 0) {
      timer = setInterval(() => {
        setCountdown((prev) => prev - 1);
      }, 1000);
    }

    return () => clearInterval(timer);
  }, [countdown]);

  const formatTime = (sec) => {
    const h = Math.floor(sec / 3600);
    const m = Math.floor((sec % 3600) / 60);
    const s = sec % 60;

    return `${String(h).padStart(2, "0")}:${String(m).padStart(
      2,
      "0"
    )}:${String(s).padStart(2, "0")}`;
  };

  /* ====================== */
  /* دخول */
  /* ====================== */

  const login = async () => {
    try {
      const res = await fetch(`${API}/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          username,
          password
        })
      });

      if (!res.ok) {
        notify("بيانات خاطئة", "error");
        return;
      }

      const data = await res.json();

      setUserData(data);
      setLogged(true);

      if (data.Role === "Admin") {
        setIsAdmin(true);
        notify("مرحباً مدير النظام");
      } else {
        setIsAdmin(false);
        notify("تم تسجيل دخول الموظف");
      }

    } catch {
      notify("فشل الاتصال", "error");
    }
  };

  /* ====================== */

  const logout = () => {
    setLogged(false);
    setIsAdmin(false);
    setUserData(null);
    setUsername("");
    setPassword("");
    setCountdown(null);
  };

  /* ====================== */
  /* GPS */
  /* ====================== */

  const getLocation = () =>
    new Promise((resolve, reject) => {
      navigator.geolocation.getCurrentPosition(
        (pos) =>
          resolve({
            lat: pos.coords.latitude,
            lng: pos.coords.longitude
          }),
        () => reject()
      );
    });

  /* ====================== */
  /* حضور */
  /* ====================== */

  const checkIn = async () => {
    try {
      const loc = await getLocation();

      await fetch(`${API}/attendance`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          employeeId: userData.Id,
          type: "حضور",
          lat: loc.lat,
          lng: loc.lng
        })
      });

      setCountdown(28800);

      notify("تم تسجيل الحضور");

    } catch {
      notify("فشل الحضور", "error");
    }
  };

  /* ====================== */
  /* انصراف */
  /* ====================== */

  const checkOut = async () => {
    try {
      const loc = await getLocation();

      await fetch(`${API}/attendance`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          employeeId: userData.Id,
          type: "انصراف",
          lat: loc.lat,
          lng: loc.lng
        })
      });

      setCountdown(null);

      notify("تم تسجيل الانصراف");

    } catch {
      notify("فشل الانصراف", "error");
    }
  };

  /* ====================== */
  /* طلب استئذان */
  /* ====================== */

  const permission = async () => {
    if (!permissionMinutes) return;

    await fetch(`${API}/requestPermission`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        employeeId: userData.Id,
        minutes: permissionMinutes
      })
    });

    setPermissionMinutes("");

    notify("تم إرسال الطلب", "info");
  };

  /* ====================== */

  const approveRequest = async (id) => {
    await fetch(`${API}/approve/${id}`, {
      method: "PUT"
    });

    loadRequests();

    notify("تمت الموافقة");
  };

  const rejectRequest = async (id) => {
    await fetch(`${API}/reject/${id}`, {
      method: "PUT"
    });

    loadRequests();

    notify("تم الرفض", "error");
  };

  /* ====================== */

  const exportExcel = () => {
    const ws = XLSX.utils.json_to_sheet(records);
    const wb = XLSX.utils.book_new();

    XLSX.utils.book_append_sheet(wb, ws, "التقرير");

    XLSX.writeFile(wb, "attendance.xlsx");
  };

  /* ====================== */
  /* LOGIN */
  /* ====================== */

  if (!logged) {
    return (
      <div className="login-page">
        <div className="login-box">
          <h1>نظام الحضور والانصراف</h1>

          <input
            placeholder="اسم المستخدم"
            onChange={(e) => setUsername(e.target.value)}
          />

          <input
            type="password"
            placeholder="كلمة المرور"
            onChange={(e) => setPassword(e.target.value)}
          />

          <button onClick={login}>دخول</button>

          <h3 className={msgClass}>{message}</h3>
        </div>
      </div>
    );
  }

  /* ====================== */
  /* EMPLOYEE */
  /* ====================== */

  if (!isAdmin) {
    return (
      <div className="dashboard">
        <div className="topbar">
          <h1>لوحة الموظف</h1>
          <button className="logout" onClick={logout}>
            خروج
          </button>
        </div>

        <h2>{liveTime.toLocaleString()}</h2>

        {countdown && (
          <div className="timer-box">
            <h2>{formatTime(countdown)}</h2>
          </div>
        )}

        <div className="btn-grid">
          <button onClick={checkIn}>حضور</button>
          <button onClick={checkOut}>انصراف</button>

          <input
            placeholder="دقائق الاستئذان"
            value={permissionMinutes}
            onChange={(e) =>
              setPermissionMinutes(e.target.value)
            }
          />

          <button onClick={permission}>
            طلب استئذان
          </button>
        </div>

        <h3 className={msgClass}>{message}</h3>
      </div>
    );
  }

  /* ====================== */
  /* ADMIN */
  /* ====================== */

  return (
    <div className="dashboard">
      <div className="topbar">
        <h1>لوحة المدير</h1>

        <button className="logout" onClick={logout}>
          خروج
        </button>
      </div>

      <h2>{liveTime.toLocaleString()}</h2>

      <div className="section">
        <h2>طلبات الاستئذان</h2>

        <table>
          <thead>
            <tr>
              <th>الموظف</th>
              <th>الدقائق</th>
              <th>الإجراء</th>
            </tr>
          </thead>

          <tbody>
            {requests.map((r) => (
              <tr key={r.Id}>
                <td>{r.Username}</td>
                <td>{r.Minutes}</td>

                <td>
                  <button
                    onClick={() =>
                      approveRequest(r.Id)
                    }
                  >
                    موافقة
                  </button>

                  <button
                    onClick={() =>
                      rejectRequest(r.Id)
                    }
                  >
                    رفض
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="section">
        <h2>السجلات</h2>

        <button onClick={exportExcel}>
          تصدير Excel
        </button>

        <table>
          <thead>
            <tr>
              <th>الموظف</th>
              <th>النوع</th>
              <th>الوقت</th>
            </tr>
          </thead>

          <tbody>
            {records.map((item) => (
              <tr key={item.Id}>
                <td>{item.Username}</td>
                <td>{item.Type}</td>
                <td>
                  {new Date(
                    item.RecordTime
                  ).toLocaleString()}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h3 className={msgClass}>{message}</h3>
    </div>
  );
}

export default App;