const express = require("express");
const cors = require("cors");
const sql = require("mssql");

const app = express();

app.use(cors());
app.use(express.json());

/* =================================== */
/* قاعدة البيانات */
/* =================================== */

const config = {
  user: "adminsql",
  password: "0509501696",
  server: "localhost",
  database: "AttendanceSystem",
  options: {
    instanceName: "SQLEXPRESS",
    trustServerCertificate: true
  }
};

/* =================================== */

sql.connect(config)
  .then(() => {
    console.log("SQL Connected 🔥");
  })
  .catch((err) => {
    console.log(err);
  });

/* =================================== */
/* تسجيل الدخول */
/* =================================== */

app.post("/login", async (req, res) => {
  const { username, password } = req.body;

  try {
    const result = await sql.query`
      SELECT TOP 1 *
      FROM Employees
      WHERE Username = ${username}
      AND Password = ${password}
    `;

    if (result.recordset.length > 0) {
      res.json(result.recordset[0]);
    } else {
      res.status(401).json({
        message: "خطأ"
      });
    }

  } catch (err) {
    res.status(500).json({
      message: err.message
    });
  }
});

/* =================================== */
/* الموظفين */
/* =================================== */

app.get("/employees", async (req, res) => {
  const result = await sql.query`
    SELECT *
    FROM Employees
    ORDER BY Id DESC
  `;

  res.json(result.recordset);
});

/* =================================== */
/* السجلات */
/* =================================== */

app.get("/records", async (req, res) => {
  const result = await sql.query`
    SELECT
    Attendance.Id,
    Employees.Username,
    Attendance.Type,
    Attendance.RecordTime
    FROM Attendance
    INNER JOIN Employees
    ON Employees.Id = Attendance.EmployeeId
    ORDER BY Attendance.Id DESC
  `;

  res.json(result.recordset);
});

/* =================================== */
/* حضور / انصراف */
/* =================================== */

app.post("/attendance", async (req, res) => {
  const {
    employeeId,
    type,
    lat,
    lng
  } = req.body;

  try {
    await sql.query`
      INSERT INTO Attendance
      (EmployeeId, Type)
      VALUES
      (${employeeId}, ${type})
    `;

    res.json({
      message: "saved"
    });

  } catch (err) {
    res.status(500).json({
      message: err.message
    });
  }
});

/* =================================== */
/* طلب استئذان */
/* =================================== */

app.post(
  "/requestPermission",
  async (req, res) => {
    const {
      employeeId,
      minutes
    } = req.body;

    await sql.query`
      INSERT INTO PermissionRequests
      (EmployeeId, Minutes, Status)
      VALUES
      (${employeeId}, ${minutes}, 'Pending')
    `;

    res.json({
      message: "sent"
    });
  }
);

/* =================================== */
/* الطلبات */
/* =================================== */

app.get("/requests", async (req, res) => {
  const result = await sql.query`
    SELECT
    PermissionRequests.Id,
    Employees.Username,
    PermissionRequests.Minutes,
    PermissionRequests.Status
    FROM PermissionRequests
    INNER JOIN Employees
    ON Employees.Id =
    PermissionRequests.EmployeeId
    WHERE Status = 'Pending'
    ORDER BY Id DESC
  `;

  res.json(result.recordset);
});

/* =================================== */
/* موافقة */
/* =================================== */

app.put("/approve/:id", async (req, res) => {
  const id = req.params.id;

  await sql.query`
    UPDATE PermissionRequests
    SET Status = 'Approved'
    WHERE Id = ${id}
  `;

  res.json({
    message: "approved"
  });
});

/* =================================== */
/* رفض */
/* =================================== */

app.put("/reject/:id", async (req, res) => {
  const id = req.params.id;

  await sql.query`
    UPDATE PermissionRequests
    SET Status = 'Rejected'
    WHERE Id = ${id}
  `;

  res.json({
    message: "rejected"
  });
});

/* =================================== */
/* إضافة موظف */
/* =================================== */

app.post("/addEmployee", async (req, res) => {
  const { username, password } = req.body;

  await sql.query`
    INSERT INTO Employees
    (Username, Password, FullName, Role)
    VALUES
    (${username}, ${password}, ${username}, 'Employee')
  `;

  res.json({
    message: "added"
  });
});

/* =================================== */
/* تعديل */
/* =================================== */

app.put("/updateEmployee", async (req, res) => {
  const {
    id,
    username,
    password
  } = req.body;

  await sql.query`
    UPDATE Employees
    SET Username = ${username},
        Password = ${password},
        FullName = ${username}
    WHERE Id = ${id}
  `;

  res.json({
    message: "updated"
  });
});

/* =================================== */
/* حذف */
/* =================================== */

app.delete(
  "/deleteEmployee/:id",
  async (req, res) => {
    const id = req.params.id;

    await sql.query`
      DELETE FROM Attendance
      WHERE EmployeeId = ${id}
    `;

    await sql.query`
      DELETE FROM Employees
      WHERE Id = ${id}
    `;

    res.json({
      message: "deleted"
    });
  }
);

/* =================================== */

app.listen(5000, () => {
  console.log(
    "Server running on 5000 🚀"
  );
});