from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
import mysql.connector
import config
from datetime import datetime, date, timedelta
import pandas as pd
import io
import json
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_mail import Mail, Message
import os
import mail_config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.config["WTF_CSRF_ENABLED"] = False

# ── MAIL ──────────────────────────────────────────────────────────────────────
app.config["MAIL_SERVER"]         = "smtp.gmail.com"
app.config["MAIL_PORT"]           = 587
app.config["MAIL_USE_TLS"]        = True
app.config["MAIL_USE_SSL"]        = False
app.config["MAIL_USERNAME"]       = mail_config.MAIL_USERNAME
app.config["MAIL_PASSWORD"]       = mail_config.MAIL_PASSWORD
app.config["MAIL_DEFAULT_SENDER"] = ("NIIST Hall Booking", mail_config.MAIL_USERNAME)
mail = Mail(app)

# ── AUTH ──────────────────────────────────────────────────────────────────────
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

class User(UserMixin):
    def __init__(self, id, name, role):
        self.id = id; self.name = name; self.role = role

@login_manager.user_loader
def load_user(user_id):
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id,name,role FROM users WHERE id=%s", (user_id,))
    u = cursor.fetchone(); conn.close()
    return User(u["id"], u["name"], u["role"]) if u else None

def get_db():
    return mysql.connector.connect(
        host=config.MYSQL_HOST, user=config.MYSQL_USER,
        password=config.MYSQL_PASSWORD, database=config.MYSQL_DB, charset="utf8mb4")

# ── EMAIL HELPERS ─────────────────────────────────────────────────────────────

def _safe_send(subject, recipients, html_body):
    try:
        if not isinstance(recipients, list):
            recipients = [recipients]
        recipients = [r for r in recipients if r and "@" in str(r)]
        if not recipients:
            print("[MAIL ERROR] No valid recipients found.")
            return
        msg = Message(subject=subject, recipients=recipients)
        msg.html = html_body
        msg.body = "Please view this email in an HTML-capable client."
        mail.send(msg)
        print(f"[MAIL SUCCESS] Sent: {subject} to {recipients}")
    except Exception as e:
        print(f"[MAIL ERROR] {e}")

def _pills(fac_list):
    if not fac_list:
        return '<span style="color:#9ca3af;font-style:italic;">None</span>'
    return "".join(
        f'<span style="display:inline-block;background:#eef2ff;color:#3730a3;'
        f'border:1px solid #c7d2fe;padding:4px 12px;border-radius:20px;'
        f'font-size:13px;font-weight:600;margin:3px;">{f}</span>' for f in fac_list)

def email_submitted(bid, hall, bdate, st, et, sess, iname, iemail, purpose, pax, etype, facs):
    html = f"""<div style="font-family:Segoe UI,sans-serif;max-width:600px;margin:auto;background:#fff;
border-radius:14px;overflow:hidden;border:1px solid #e5e7eb;">
<div style="background:linear-gradient(135deg,#004a99,#1d4ed8);padding:28px 36px;text-align:center;">
<h1 style="color:#fff;font-size:22px;margin:0;font-weight:800;">CSIR-NIIST</h1>
<p style="color:rgba(255,255,255,.75);margin:5px 0 0;font-size:13px;">Hall Booking Management System</p>
</div>
<div style="padding:28px 36px;">
<div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;padding:14px 18px;margin-bottom:20px;">
<p style="margin:0;font-weight:700;color:#166534;font-size:15px;">&#x2705; Booking Request Submitted</p>
<p style="margin:5px 0 0;color:#16a34a;font-size:13px;">Your request is pending admin approval.</p>
</div>
<table style="width:100%;border-collapse:collapse;font-size:14px;">
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;width:38%;">Reference ID</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;font-weight:700;font-family:monospace;color:#004a99;">{bid}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Hall</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;font-weight:600;">{hall}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Date</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;font-weight:600;">{bdate}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Time</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{st} &#x2013; {et} ({sess})</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Indenter</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{iname}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Participants</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{pax}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Event Type</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{etype}</td></tr>
<tr><td style="padding:9px 0;color:#6b7280;vertical-align:top;">Purpose</td>
<td style="padding:9px 0;">{purpose}</td></tr>
</table>
<div style="margin-top:18px;">
<p style="margin:0 0 8px;font-size:12px;font-weight:700;color:#374151;text-transform:uppercase;letter-spacing:.06em;">Facilities Requested</p>
{_pills(facs)}</div>
<div style="background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:13px 18px;margin-top:18px;">
<p style="margin:0;font-size:13px;color:#92400e;">&#x23F3; Pending approval. You will receive another email once approved.</p>
</div></div>
<div style="background:#f9fafb;padding:16px 36px;text-align:center;border-top:1px solid #e5e7eb;">
<p style="margin:0;font-size:12px;color:#9ca3af;">CSIR-NIIST &#x2022; Pappanamcode, Thiruvananthapuram &#x2013; 695019</p>
</div></div>"""
    _safe_send(f"Booking Submitted \u2013 {bid}", iemail, html)

def email_approved_indenter(bid, hall, bdate, st, et, iname, iemail, inc_name, inc_phone, facs):
    html = f"""<div style="font-family:Segoe UI,sans-serif;max-width:600px;margin:auto;background:#fff;
border-radius:14px;overflow:hidden;border:1px solid #e5e7eb;">
<div style="background:linear-gradient(135deg,#004a99,#1d4ed8);padding:28px 36px;text-align:center;">
<h1 style="color:#fff;font-size:22px;margin:0;font-weight:800;">CSIR-NIIST</h1>
</div>
<div style="padding:28px 36px;">
<div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;padding:14px 18px;margin-bottom:20px;">
<p style="margin:0;font-weight:700;color:#166534;font-size:16px;">&#x1F389; Your Booking is APPROVED!</p>
<p style="margin:5px 0 0;color:#16a34a;font-size:13px;">Dear {iname}, your hall booking has been approved.</p>
</div>
<table style="width:100%;border-collapse:collapse;font-size:14px;">
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;width:38%;">Reference ID</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;font-weight:700;font-family:monospace;color:#004a99;">{bid}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Hall</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;font-weight:700;">{hall}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Date</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;font-weight:700;">{bdate}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Time</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{st} &#x2013; {et}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Assigned Incharge</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;font-weight:600;">{inc_name}</td></tr>
<tr><td style="padding:9px 0;color:#6b7280;">Incharge Contact</td>
<td style="padding:9px 0;">{inc_phone}</td></tr>
</table>
<div style="margin-top:18px;"><p style="margin:0 0 8px;font-size:12px;font-weight:700;color:#374151;text-transform:uppercase;letter-spacing:.06em;">Approved Facilities</p>
{_pills(facs)}</div>
<div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:10px;padding:13px 18px;margin-top:18px;">
<p style="margin:0;font-size:13px;color:#1e40af;">Contact incharge <strong>{inc_name}</strong> at <strong>{inc_phone}</strong> for coordination.</p>
</div></div>
<div style="background:#f9fafb;padding:16px 36px;text-align:center;border-top:1px solid #e5e7eb;">
<p style="margin:0;font-size:12px;color:#9ca3af;">CSIR-NIIST &#x2022; Thiruvananthapuram &#x2013; 695019</p>
</div></div>"""
    _safe_send(f"APPROVED \u2013 Booking {bid}", iemail, html)

def email_approved_incharge(bid, hall, bdate, st, et, sess,
                             iname, iemail, desig, div, contact,
                             purpose, pax, etype, facs, inc_name, inc_email):
    html = f"""<div style="font-family:Segoe UI,sans-serif;max-width:620px;margin:auto;background:#fff;
border-radius:14px;overflow:hidden;border:1px solid #e5e7eb;">
<div style="background:linear-gradient(135deg,#1a1f36,#374151);padding:24px 36px;">
<p style="color:#ffc107;font-size:11px;margin:0;font-weight:700;text-transform:uppercase;letter-spacing:.12em;">CSIR-NIIST &#x2022; Duty Assignment</p>
<h2 style="color:#fff;font-size:20px;margin:8px 0 0;font-weight:800;">&#x1F4CC; New Duty Assigned</h2>
</div>
<div style="padding:26px 36px;">
<p style="margin:0 0 18px;font-size:14px;color:#374151;">Dear <strong>{inc_name}</strong>, you have been assigned as incharge. Please make all necessary arrangements.</p>
<div style="background:#f8faff;border:1.5px solid #e8ecf4;border-radius:12px;padding:18px;margin-bottom:14px;">
<p style="margin:0 0 10px;font-size:11px;font-weight:700;color:#9ca3af;text-transform:uppercase;letter-spacing:.1em;">Booking Details</p>
<table style="width:100%;border-collapse:collapse;font-size:14px;">
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;width:38%;">Ref ID</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;font-weight:700;font-family:monospace;color:#004a99;">{bid}</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;">Hall</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;font-weight:700;">{hall}</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;">Date</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;font-weight:700;">{bdate}</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;">Time</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;">{sess} &#x2014; {st} to {et}</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;">Event Type</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;">{etype}</td></tr>
<tr><td style="padding:7px 0;color:#6b7280;vertical-align:top;">Purpose</td>
<td style="padding:7px 0;">{purpose}</td></tr>
</table></div>
<div style="background:#f8faff;border:1.5px solid #e8ecf4;border-radius:12px;padding:18px;margin-bottom:14px;">
<p style="margin:0 0 10px;font-size:11px;font-weight:700;color:#9ca3af;text-transform:uppercase;letter-spacing:.1em;">Indenter Information</p>
<table style="width:100%;border-collapse:collapse;font-size:14px;">
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;width:38%;">Name</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;font-weight:700;">{iname}</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;">Designation</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;">{desig}</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;">Division</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;">{div}</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;">Email</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;">{iemail}</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #f1f3f9;color:#6b7280;">Contact</td>
<td style="padding:7px 0;border-bottom:1px solid #f1f3f9;">{contact}</td></tr>
<tr><td style="padding:7px 0;color:#6b7280;">Participants</td>
<td style="padding:7px 0;">{pax}</td></tr>
</table></div>
<div style="background:#f8faff;border:1.5px solid #e8ecf4;border-radius:12px;padding:18px;">
<p style="margin:0 0 10px;font-size:11px;font-weight:700;color:#9ca3af;text-transform:uppercase;letter-spacing:.1em;">&#x1F6E0; Facilities to Arrange</p>
{_pills(facs)}</div>
<div style="background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:13px 18px;margin-top:16px;">
<p style="margin:0;font-size:13px;color:#92400e;">&#x26A0; Ensure all facilities are ready <strong>30 minutes before</strong> the event.</p>
</div></div>
<div style="background:#f9fafb;padding:16px 36px;text-align:center;border-top:1px solid #e5e7eb;">
<p style="margin:0;font-size:12px;color:#9ca3af;">CSIR-NIIST &#x2022; Thiruvananthapuram &#x2013; 695019</p>
</div></div>"""
    _safe_send(f"Duty Assignment \u2013 {bid} | {hall} on {bdate}", inc_email, html)

def email_rejected(bid, hall, bdate, iname, iemail, reason):
    html = f"""<div style="font-family:Segoe UI,sans-serif;max-width:600px;margin:auto;background:#fff;
border-radius:14px;overflow:hidden;border:1px solid #e5e7eb;">
<div style="background:#1a1f36;padding:26px 36px;text-align:center;">
<h1 style="color:#fff;font-size:20px;margin:0;font-weight:800;">CSIR-NIIST</h1>
</div>
<div style="padding:28px 36px;">
<div style="background:#fef2f2;border:1px solid #fecaca;border-radius:10px;padding:14px 18px;margin-bottom:20px;">
<p style="margin:0;font-weight:700;color:#991b1b;font-size:15px;">&#x274C; Booking Not Approved</p>
<p style="margin:5px 0 0;color:#dc2626;font-size:13px;">Dear {iname}, your booking could not be approved.</p>
</div>
<table style="width:100%;border-collapse:collapse;font-size:14px;">
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;width:38%;">Reference ID</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;font-weight:700;font-family:monospace;color:#991b1b;">{bid}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Hall</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{hall}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Date</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{bdate}</td></tr>
<tr><td style="padding:9px 0;color:#6b7280;vertical-align:top;">Reason</td>
<td style="padding:9px 0;color:#991b1b;">{reason or "Not specified"}</td></tr>
</table>
<div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:10px;padding:13px 18px;margin-top:18px;">
<p style="margin:0;font-size:13px;color:#1e40af;">You may submit a new request for a different date/time.</p>
</div></div></div>"""
    _safe_send(f"Booking {bid} \u2013 Not Approved", iemail, html)

# ── EMPLOYEE AUTOCOMPLETE API ─────────────────────────────────────────────────

@app.route("/api/employees/search")
def employee_search():
    q = request.args.get("q","").strip()
    if not q: return jsonify([])
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id,name,designation,division,email,contact_no FROM employees "
        "WHERE name LIKE %s ORDER BY name ASC LIMIT 10", (f"{q}%",))
    r = cursor.fetchall(); conn.close()
    return jsonify(r)

# ── EMPLOYEE MANAGEMENT ───────────────────────────────────────────────────────

@app.route("/admin/employees")
@login_required
def manage_employees():
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM employees ORDER BY name ASC")
    employees = cursor.fetchall(); conn.close()
    return render_template("manage_employees.html", employees=employees)

@app.route("/admin/employees/add", methods=["POST"])
@login_required
def add_employee():
    conn = get_db(); cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO employees (name,designation,division,email,contact_no) VALUES (%s,%s,%s,%s,%s)",
            (request.form.get("name","").strip(), request.form.get("designation","").strip(),
             request.form.get("division","").strip(), request.form.get("email","").strip(),
             request.form.get("contact_no","").strip()))
        conn.commit(); flash("Employee added!", "success")
    except mysql.connector.IntegrityError:
        flash("An employee with that email already exists.", "danger")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    finally:
        conn.close()
    return redirect(url_for("manage_employees"))

@app.route("/admin/employees/edit/<int:emp_id>", methods=["POST"])
@login_required
def edit_employee(emp_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute(
        "UPDATE employees SET name=%s,designation=%s,division=%s,email=%s,contact_no=%s WHERE id=%s",
        (request.form.get("name","").strip(), request.form.get("designation","").strip(),
         request.form.get("division","").strip(), request.form.get("email","").strip(),
         request.form.get("contact_no","").strip(), emp_id))
    conn.commit(); conn.close()
    flash("Employee updated.", "success")
    return redirect(url_for("manage_employees"))

@app.route("/admin/employees/delete/<int:emp_id>", methods=["GET","POST"])
@login_required
def delete_employee(emp_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE id=%s", (emp_id,))
    conn.commit(); conn.close()
    flash("Employee removed.", "warning")
    return redirect(url_for("manage_employees"))

# ── HOME ──────────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM halls")
    halls = cursor.fetchall(); conn.close()
    return render_template("home.html", halls=halls)

# ── BOOKING CONFLICT DETECTION (single definition) ───────────────────────────

def _has_conflict(cursor, hall_id, bdate, session, start_t, end_t, exclude_id=None):
    """
    Returns a conflicting booking row if one exists, else None.
    Handles: Full-day blocks everything, FN/AN/Custom time overlap.
    Only checks active statuses: pending, approved, confirmed.
    """
    sql = """SELECT id,booking_id,session,start_time,end_time,status
             FROM bookings
             WHERE hall_id=%s AND date=%s
               AND LOWER(status) IN ('pending','approved','confirmed')"""
    params = [hall_id, bdate]
    if exclude_id:
        sql += " AND id!=%s"; params.append(exclude_id)
    cursor.execute(sql, params)
    rows = cursor.fetchall()

    def tm(t):
        if isinstance(t, timedelta):
            return int(t.total_seconds() // 60)
        h, m = str(t).split(":")[:2]
        return int(h) * 60 + int(m)

    ns, ne = tm(start_t), tm(end_t)
    for row in rows:
        es = str(row["session"] or "").upper()
        rs, re = tm(row["start_time"]), tm(row["end_time"])
        # Full day blocks ALL sessions on that date for that hall
        if session.upper() == "FULL" or es == "FULL":
            return row
        # Time range overlap
        if ns < re and rs < ne:
            return row
    return None

# ── BOOK HALL ─────────────────────────────────────────────────────────────────

@app.route("/book", methods=["GET", "POST"])
def book_hall():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    show_form = False
    form_data = {}
    hall_facilities = []

    cursor.execute("SELECT id, hall_name FROM halls ORDER BY hall_name ASC")
    halls_list = cursor.fetchall()

    if request.method == "POST":
        hall_id  = request.form.get("hall_id")
        date_str = request.form.get("date")
        session  = request.form.get("session", "FN")

        if not date_str:
            flash("Please select a date.", "danger")
            conn.close()
            return redirect(url_for("book_hall"))

        try:
            bdate = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            flash("Invalid date format.", "danger")
            conn.close()
            return redirect(url_for("book_hall"))

        if bdate < date.today():
            flash("Cannot book a past date.", "danger")
            conn.close()
            return redirect(url_for("book_hall"))

        if   session == "FN":   st, et = "09:00:00", "13:00:00"
        elif session == "AN":   st, et = "14:00:00", "17:30:00"
        elif session == "Full": st, et = "09:00:00", "17:30:00"
        else:
            st = (request.form.get("start_time") or "00:00") + ":00"
            et = (request.form.get("end_time")   or "23:59") + ":00"

        # ── CHECK AVAILABILITY ──
        if "check" in request.form:
            show_form = False
            conflict = _has_conflict(cursor, hall_id, bdate, session, st, et)
            if conflict:
                cs = str(conflict["start_time"])[:5]
                ce = str(conflict["end_time"])[:5]
                flash(f"Hall already booked {cs}\u2013{ce} "
                      f"(Ref: {conflict['booking_id'] or 'N/A'}, Status: {conflict['status']}).", "danger")
            else:
                flash("Hall is available! Please complete Step 2 below.", "success")
                show_form = True
                cursor.execute(
                    "SELECT facility_name FROM hall_facilities WHERE hall_id=%s ORDER BY id ASC",
                    (hall_id,))
                hall_facilities = [r["facility_name"] for r in cursor.fetchall()]
                form_data = {
                    "hall_id": hall_id, "date": date_str, "session": session,
                    "start_time": st[:5], "end_time": et[:5]
                }
            conn.close()
            return render_template("book.html", halls=halls_list, show_form=show_form,
                                   form_data=form_data, hall_facilities=hall_facilities,
                                   today_min=date.today().isoformat())

        # ── SUBMIT BOOKING ──
        elif "submit" in request.form:
            # Race-condition guard
            conflict = _has_conflict(cursor, hall_id, bdate, session, st, et)
            if conflict:
                flash("This slot was just taken by another user. Please choose another time.", "danger")
                conn.close()
                return redirect(url_for("book_hall"))

            name    = request.form.get("indenter_name", "").strip()
            iemail  = request.form.get("indenter_email", "").strip()
            desig   = request.form.get("designation", "").strip()
            div     = request.form.get("division", "").strip()
            cno     = request.form.get("contact_no", "").strip()
            pax     = request.form.get("participants", 0)
            etype   = request.form.get("event_type", "")
            purpose = request.form.get("purpose", "").strip() or "General Event"

            cursor.execute("SELECT facility_name FROM hall_facilities WHERE hall_id=%s", (hall_id,))
            all_facs = [r["facility_name"] for r in cursor.fetchall()]
            sel_facs = [f for f in all_facs if request.form.get(f"fac_{f}")]

            cursor.execute("SELECT hall_name FROM halls WHERE id=%s", (hall_id,))
            hr = cursor.fetchone()
            hall_name = hr["hall_name"] if hr else "Hall"

            cursor.execute("""INSERT INTO bookings
                (hall_id, user_id, date, session, start_time, end_time, purpose,
                 indenter_name, indenter_email, designation, division, contact_no,
                 participants, event_type, status, selected_facilities)
                VALUES (%s, 1, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending', %s)""",
                (hall_id, bdate, session, st, et, purpose,
                 name, iemail, desig, div, cno, pax, etype, json.dumps(sel_facs)))
            new_id = cursor.lastrowid
            bid = f"NIIST-{new_id:07d}"
            cursor.execute("UPDATE bookings SET booking_id=%s WHERE id=%s", (bid, new_id))

            # Save employee only if new (INSERT IGNORE — never overwrites existing)
            if name and iemail:
                cursor.execute(
                    "INSERT IGNORE INTO employees (name,designation,division,email,contact_no) "
                    "VALUES (%s,%s,%s,%s,%s)",
                    (name, desig, div, iemail, cno))
            conn.commit()
            conn.close()

            email_submitted(bid, hall_name, bdate, st[:5], et[:5], session,
                            name, iemail, purpose, pax, etype, sel_facs)

            flash(f"Booking submitted! Ref ID: {bid}. Confirmation email sent.", "success")
            return redirect(url_for("book_hall"))

    conn.close()
    return render_template("book.html", halls=halls_list, show_form=show_form,
                           form_data=form_data, hall_facilities=hall_facilities,
                           today_min=date.today().isoformat())

# ── ADMIN DASHBOARD ───────────────────────────────────────────────────────────

@app.route("/admin")
@login_required
def admin_dashboard():
    page     = request.args.get("page", 1, type=int)
    per_page = 50
    offset   = (page - 1) * per_page
    now      = datetime.now()
    today    = date.today()
    conn     = get_db()
    cursor   = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT b.*, h.hall_name,
               u.name AS incharge_name,
               u.email AS incharge_email,
               u.contact_no AS incharge_phone
        FROM bookings b
        LEFT JOIN halls h ON b.hall_id = h.id
        LEFT JOIN users u ON b.assigned_incharge_id = u.id
        ORDER BY b.date DESC, b.start_time DESC""")
    all_b = cursor.fetchall()

    new_req = []; approved = []; rejected = []; history = []; todays = []

    for b in all_b:
        try:
            b["facilities_list"] = json.loads(b.get("selected_facilities") or "[]")
        except:
            b["facilities_list"] = []

        try:
            et = b["end_time"]
            if isinstance(et, timedelta): eto = (datetime.min + et).time()
            else: eto = datetime.strptime(str(et), "%H:%M:%S").time()
            end_dt = datetime.combine(b["date"], eto)
        except:
            end_dt = datetime.combine(b["date"], datetime.max.time())

        st = str(b.get("status") or "pending").lower()

        if b["date"] == today and st in ["approved", "confirmed"]:
            todays.append(b)

        if end_dt < now:
            history.append(b)
        else:
            if st == "pending":                new_req.append(b)
            elif st in ["approved","confirmed"]: approved.append(b)
            elif st == "rejected":             rejected.append(b)
            else:                              history.append(b)

    total_history_count = len(history)
    total_pages         = max(1, (total_history_count + per_page - 1) // per_page)
    paginated_history   = history[offset: offset + per_page]

    cursor.execute("SELECT id, name, email, contact_no FROM users WHERE role='incharge'")
    incharges = cursor.fetchall()

    cursor.execute("SELECT * FROM halls ORDER BY hall_name ASC")
    halls = cursor.fetchall()
    for hall in halls:
        cursor.execute(
            "SELECT id, facility_name FROM hall_facilities WHERE hall_id=%s ORDER BY id ASC",
            (hall["id"],))
        hall["facilities"] = cursor.fetchall()

    cursor.execute("SELECT * FROM employees ORDER BY name ASC")
    employees = cursor.fetchall()
    conn.close()

    return render_template("admin_dashboard.html",
        new_requests=new_req, todays_bookings=todays,
        approved=approved, rejected=rejected,
        history=paginated_history,
        current_page=page, total_pages=total_pages,
        incharges=incharges, halls=halls,
        employees=employees, today_date=today)

# ── ADMIN ACTIONS ─────────────────────────────────────────────────────────────

@app.route("/admin/approve/<int:bid>", methods=["POST"])
@login_required
def approve_booking(bid):
    iid    = request.form.get("incharge_id")
    conn   = get_db(); cursor = conn.cursor(dictionary=True)
    cursor.execute("""SELECT b.*,h.hall_name FROM bookings b
                      JOIN halls h ON b.hall_id=h.id WHERE b.id=%s""", (bid,))
    t = cursor.fetchone()
    cursor.execute("UPDATE bookings SET status='Approved',assigned_incharge_id=%s WHERE id=%s", (iid, bid))
    cursor.execute("SELECT id,name,email,contact_no FROM users WHERE id=%s", (iid,))
    inc = cursor.fetchone()
    conn.commit(); conn.close()

    if not t:
        flash("Booking not found.", "danger")
        return redirect(url_for("admin_dashboard"))

    try:    facs = json.loads(t.get("selected_facilities") or "[]")
    except: facs = []

    inc_name  = inc["name"]       if inc else "Incharge"
    inc_email = inc["email"]      if inc else ""
    inc_phone = inc["contact_no"] if inc else ""

    email_approved_indenter(t["booking_id"], t["hall_name"], t["date"],
                            str(t["start_time"])[:5], str(t["end_time"])[:5],
                            t["indenter_name"], t["indenter_email"],
                            inc_name, inc_phone, facs)

    email_approved_incharge(t["booking_id"], t["hall_name"], t["date"],
                            str(t["start_time"])[:5], str(t["end_time"])[:5], t["session"],
                            t["indenter_name"], t["indenter_email"],
                            t["designation"], t["division"], t["contact_no"],
                            t["purpose"], t["participants"], t["event_type"],
                            facs, inc_name, inc_email)

    flash("Booking Approved! Emails sent to indenter and incharge.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/reject/<int:bid>", methods=["POST"])
@login_required
def reject_booking(bid):
    remarks = request.form.get("admin_remarks", "").strip()
    conn    = get_db(); cursor = conn.cursor(dictionary=True)

    # Fetch full details BEFORE updating (to capture assigned incharge)
    cursor.execute("""
        SELECT b.booking_id, b.indenter_name, b.indenter_email,
               b.date, b.start_time, b.end_time,
               h.hall_name,
               u.name  AS incharge_name,
               u.email AS incharge_email
        FROM bookings b
        JOIN halls h ON b.hall_id = h.id
        LEFT JOIN users u ON b.assigned_incharge_id = u.id
        WHERE b.id = %s
    """, (bid,))
    t = cursor.fetchone()

    cursor.execute(
        "UPDATE bookings SET status='rejected', admin_remarks=%s, assigned_incharge_id=NULL WHERE id=%s",
        (remarks, bid))
    conn.commit(); conn.close()

    if t:
        # Email indenter
        if t.get("indenter_email"):
            email_rejected(t["booking_id"], t["hall_name"], t["date"],
                           t["indenter_name"], t["indenter_email"], remarks)
        # Email incharge (only if one was assigned)
        if t.get("incharge_email"):
            _safe_send(
                subject=f"[NIIST] Booking CANCELLED \u2013 {t['booking_id']}",
                recipients=t["incharge_email"],
                html_body=f"""<div style="font-family:Segoe UI,sans-serif;max-width:600px;margin:auto;
background:#fff;border-radius:14px;overflow:hidden;border:1px solid #e5e7eb;">
<div style="background:#1a1f36;padding:24px 36px;text-align:center;">
<h1 style="color:#fff;font-size:20px;margin:0;font-weight:800;">CSIR-NIIST</h1>
<p style="color:#ffc107;margin:4px 0 0;font-size:12px;letter-spacing:.08em;">DUTY CANCELLATION NOTICE</p>
</div>
<div style="padding:28px 36px;">
<div style="background:#fef2f2;border:1px solid #fecaca;border-radius:10px;padding:14px 18px;margin-bottom:20px;">
<p style="margin:0;font-weight:700;color:#991b1b;font-size:15px;">&#x274C; Booking Rejected \u2014 Your Duty is Cancelled</p>
<p style="margin:5px 0 0;color:#dc2626;font-size:13px;">Dear {t['incharge_name']}, the booking assigned to you has been rejected by the admin.</p>
</div>
<table style="width:100%;border-collapse:collapse;font-size:14px;">
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;width:38%;">Reference ID</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;font-weight:700;font-family:monospace;color:#991b1b;">{t['booking_id']}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Hall</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{t['hall_name']}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Date</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{t['date']}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Time</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{str(t['start_time'])[:5]} \u2013 {str(t['end_time'])[:5]}</td></tr>
<tr><td style="padding:9px 0;border-bottom:1px solid #f3f4f6;color:#6b7280;">Indenter</td>
<td style="padding:9px 0;border-bottom:1px solid #f3f4f6;">{t['indenter_name']}</td></tr>
<tr><td style="padding:9px 0;color:#6b7280;vertical-align:top;">Reason</td>
<td style="padding:9px 0;color:#991b1b;font-weight:600;">{remarks or 'Not specified'}</td></tr>
</table>
<div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:10px;padding:13px 18px;margin-top:18px;">
<p style="margin:0;font-size:13px;color:#1e40af;">No action is required from your side. This duty has been cancelled.</p>
</div></div>
<div style="background:#f9fafb;padding:16px 36px;text-align:center;border-top:1px solid #e5e7eb;">
<p style="margin:0;font-size:12px;color:#9ca3af;">CSIR-NIIST &#x2022; Pappanamcode, Thiruvananthapuram \u2013 695019</p>
</div></div>"""
            )
        flash("Booking rejected. Notifications sent.", "warning")
    else:
        flash("Booking rejected.", "warning")

    return redirect(url_for("admin_dashboard"))

@app.route("/admin/undo/<int:bid>", methods=["POST"])
@login_required
def undo_rejection(bid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute(
        "UPDATE bookings SET status='pending',admin_remarks=NULL,assigned_incharge_id=NULL WHERE id=%s",
        (bid,))
    conn.commit(); conn.close()
    flash("Booking restored to New Requests.", "info")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/add_incharge", methods=["POST"])
@login_required
def add_incharge():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (name,username,email,password,role,contact_no) VALUES (%s,%s,%s,%s,'incharge',%s)",
        (request.form.get("name"), request.form.get("email"),
         request.form.get("email"), "niist123", request.form.get("contact_no")))
    conn.commit(); conn.close()
    flash("Incharge added!", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/delete_user/<int:uid>", methods=["POST"])
@login_required
def delete_user(uid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id=%s AND role='incharge'", (uid,))
    conn.commit(); conn.close()
    flash("Incharge removed.", "warning")
    return redirect(url_for("admin_dashboard"))

# ── HALLS MANAGEMENT ──────────────────────────────────────────────────────────

@app.route("/manage_halls", methods=["GET", "POST"])
@login_required
def manage_halls():
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        if "add_hall" in request.form:
            hn = request.form.get("hall_name", "").strip()
            if hn:
                try:
                    cursor.execute("INSERT INTO halls (hall_name) VALUES (%s)", (hn,))
                    conn.commit()
                    flash(f"Hall '{hn}' added!", "success")
                except mysql.connector.Error as e:
                    flash(f"Error: {e}", "danger")

        elif "add_facility" in request.form:
            hid = request.form.get("hall_id")
            fn  = request.form.get("facility_name", "").strip()
            if hid and fn:
                cursor.execute(
                    "INSERT INTO hall_facilities (hall_id, facility_name) VALUES (%s,%s)", (hid, fn))
                conn.commit()
                flash(f"Facility '{fn}' added!", "success")

        elif "add_event_type" in request.form:
            hid = request.form.get("hall_id")
            et  = request.form.get("event_type_name", "").strip()
            if hid and et:
                cursor.execute(
                    "INSERT INTO hall_event_types (hall_id, event_type) VALUES (%s,%s)", (hid, et))
                conn.commit()
                flash(f"Event type '{et}' added!", "success")

    cursor.execute("SELECT * FROM halls ORDER BY hall_name ASC")
    halls = cursor.fetchall()
    for h in halls:
        cursor.execute(
            "SELECT id, facility_name FROM hall_facilities WHERE hall_id=%s ORDER BY id ASC",
            (h["id"],))
        h["facilities"] = cursor.fetchall()
        cursor.execute(
            "SELECT id, event_type FROM hall_event_types WHERE hall_id=%s ORDER BY id ASC",
            (h["id"],))
        h["event_types"] = cursor.fetchall()

    cursor.close(); conn.close()
    return render_template("manage_halls.html", halls=halls)

@app.route("/delete_event_type/<int:etid>")
@login_required
def delete_event_type(etid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("DELETE FROM hall_event_types WHERE id=%s", (etid,))
    conn.commit(); conn.close()
    flash("Event type removed.", "info")
    return redirect(url_for("manage_halls"))

@app.route("/api/hall-event-types")
def hall_event_types_api():
    hall_id = request.args.get("hall_id")
    if not hall_id: return jsonify([])
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT event_type FROM hall_event_types WHERE hall_id=%s ORDER BY id ASC", (hall_id,))
    types = [r["event_type"] for r in cursor.fetchall()]
    conn.close()
    return jsonify(types)

@app.route("/api/hall-facilities")
def hall_facilities_api():
    hall_id = request.args.get("hall_id")
    if not hall_id: return jsonify([])
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT facility_name FROM hall_facilities WHERE hall_id=%s ORDER BY id ASC", (hall_id,))
    facs = [r["facility_name"] for r in cursor.fetchall()]
    conn.close()
    return jsonify(facs)

@app.route("/delete_hall/<int:hid>")
@login_required
def delete_hall(hid):
    if current_user.role != "admin":
        flash("Unauthorized!", "danger"); return redirect(url_for("home"))
    conn = get_db(); cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM hall_event_types WHERE hall_id=%s", (hid,))
        cursor.execute("DELETE FROM hall_facilities WHERE hall_id=%s", (hid,))
        cursor.execute("DELETE FROM bookings WHERE hall_id=%s", (hid,))
        cursor.execute("DELETE FROM halls WHERE id=%s", (hid,))
        conn.commit(); flash("Hall deleted.", "success")
    except Exception as e:
        conn.rollback(); flash(f"Error: {e}", "danger")
    finally:
        cursor.close(); conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/delete_facility/<int:fid>")
@login_required
def delete_facility(fid):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("DELETE FROM hall_facilities WHERE id=%s", (fid,))
    conn.commit(); conn.close()
    flash("Facility removed.", "info")
    return redirect(url_for("manage_halls"))

@app.route("/edit_hall/<int:hid>")
@login_required
def edit_hall(hid):
    nn = request.args.get("new_name", "").strip()
    if nn:
        conn = get_db(); cursor = conn.cursor()
        cursor.execute("UPDATE halls SET hall_name=%s WHERE id=%s", (nn, hid))
        conn.commit(); conn.close()
        flash("Hall renamed.", "success")
    return redirect(url_for("admin_dashboard"))

# ── REPORTS & CHAT ────────────────────────────────────────────────────────────

@app.route("/download-excel-custom/<status>")
@login_required
def download_excel_custom(status):
    allowed = {"all", "pending", "Approved", "rejected", "confirmed"}
    if status not in allowed:
        flash("Invalid filter.", "danger"); return redirect(url_for("admin_dashboard"))
    conn = get_db()
    df = (pd.read_sql("SELECT * FROM bookings", conn) if status == "all"
          else pd.read_sql("SELECT * FROM bookings WHERE status=%s", conn, params=(status,)))
    conn.close()
    out = io.BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as w:
        df.to_excel(w, index=False)
    out.seek(0)
    return send_file(out, mimetype="application/vnd.ms-excel",
                     as_attachment=True, download_name=f"NIIST_Bookings_{status}.xlsx")

@app.route("/chat")
@login_required
def chat():
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    cursor.execute("""SELECT cm.*,u.name AS sender_name FROM chat_messages cm
                      JOIN users u ON cm.sender_id=u.id ORDER BY timestamp ASC""")
    msgs = cursor.fetchall(); conn.close()
    return render_template("chat.html", messages=msgs)

@app.route("/send_message", methods=["POST"])
@login_required
def send_message():
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("INSERT INTO chat_messages (sender_id,message) VALUES (%s,%s)",
                   (current_user.id, request.form.get("message")))
    conn.commit(); conn.close()
    return redirect(url_for("chat"))

@app.route("/api/calendar-data")
def calendar_data():
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    cursor.execute("""SELECT b.date,h.hall_name,b.booking_id,b.start_time,b.end_time
                      FROM bookings b JOIN halls h ON b.hall_id=h.id
                      WHERE b.status IN ('Approved','confirmed')""")
    rows = cursor.fetchall(); conn.close()

    def td(t):
        if isinstance(t, timedelta):
            s = int(t.total_seconds())
            return f"{s//3600:02d}:{(s%3600)//60:02d}:00"
        return str(t)

    events = []
    for r in rows:
        d = r["date"]
        if isinstance(d, str):
            d = datetime.strptime(d, "%Y-%m-%d").date()
        s = td(r["start_time"]); e = td(r["end_time"])
        events.append({
            "title": f"{r['hall_name']} ({s[:5]}\u2013{e[:5]})",
            "start": f"{d.isoformat()}T{s}",
            "end":   f"{d.isoformat()}T{e}",
            "color": "#004a99"
        })
    return jsonify(events)

# ── AUTH ──────────────────────────────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin_dashboard"))
    if request.method == "POST":
        conn   = get_db(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                       (request.form.get("username","").strip(),
                        request.form.get("password","")))
        u = cursor.fetchone(); conn.close()
        if u:
            login_user(User(u["id"], u["name"], u["role"]), remember=True)
            return redirect(request.args.get("next") or url_for("admin_dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    logout_user(); return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
