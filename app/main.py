import os
import re
import csv
import io
from datetime import datetime, timedelta
from typing import Optional

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db, init_db
from app.models import Webinar, Registration
from app.auth import (
    verify_password, create_session_token, get_current_admin,
    COOKIE_NAME, MAX_AGE
)

app = FastAPI(title="Webinar Schedule App")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")


def format_date_russian(date_str: str) -> str:
    months = [
        "января", "февраля", "марта", "апреля", "мая", "июня",
        "июля", "августа", "сентября", "октября", "ноября", "декабря"
    ]
    date = datetime.fromisoformat(date_str)
    return f"{date.day} {months[date.month - 1]} {date.year}"


def format_duration(minutes: int) -> str:
    if minutes < 60:
        return f"{minutes} мин"
    hours = minutes // 60
    mins = minutes % 60
    if mins == 0:
        return f"{hours} ч"
    return f"{hours} ч {mins} мин"


templates.env.filters["format_date_russian"] = format_date_russian
templates.env.filters["format_duration"] = format_duration


@app.on_event("startup")
def on_startup():
    init_db()


# ==================== PUBLIC ROUTES ====================

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    webinars = db.query(Webinar).order_by(Webinar.date, Webinar.time).all()
    upcoming = [w for w in webinars if not w.is_past]
    return templates.TemplateResponse("index.html", {
        "request": request,
        "webinars": upcoming
    })


@app.get("/webinar/{webinar_id}", response_class=HTMLResponse)
def webinar_detail(request: Request, webinar_id: int, db: Session = Depends(get_db)):
    webinar = db.query(Webinar).filter(Webinar.id == webinar_id).first()
    if not webinar:
        raise HTTPException(status_code=404, detail="Вебинар не найден")
    return templates.TemplateResponse("webinar_detail.html", {
        "request": request,
        "webinar": webinar
    })


@app.post("/register", response_class=HTMLResponse)
def register(
    request: Request,
    webinar_id: int = Form(...),
    name: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db)
):
    webinar = db.query(Webinar).filter(Webinar.id == webinar_id).first()

    if not webinar:
        return templates.TemplateResponse("partials/registration_error.html", {
            "request": request,
            "error": "Вебинар не найден",
            "webinar_id": webinar_id
        })

    if webinar.is_past:
        return templates.TemplateResponse("partials/registration_error.html", {
            "request": request,
            "error": "Регистрация на этот вебинар закрыта",
            "webinar_id": webinar_id
        })

    if webinar.is_full:
        return templates.TemplateResponse("partials/registration_error.html", {
            "request": request,
            "error": "Все места заняты",
            "webinar_id": webinar_id
        })

    email_pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    if not re.match(email_pattern, email):
        return templates.TemplateResponse("partials/registration_error.html", {
            "request": request,
            "error": "Некорректный email",
            "webinar_id": webinar_id
        })

    existing = db.query(Registration).filter(
        Registration.webinar_id == webinar_id,
        Registration.email.ilike(email)
    ).first()

    if existing:
        return templates.TemplateResponse("partials/registration_error.html", {
            "request": request,
            "error": "Вы уже зарегистрированы на этот вебинар",
            "webinar_id": webinar_id
        })

    registration = Registration(
        webinar_id=webinar_id,
        name=name.strip(),
        email=email.strip().lower()
    )
    db.add(registration)
    db.commit()

    return templates.TemplateResponse("partials/registration_success.html", {
        "request": request,
        "webinar": webinar
    })


@app.get("/webinar/{webinar_id}/calendar.ics")
def download_ics(webinar_id: int, db: Session = Depends(get_db)):
    webinar = db.query(Webinar).filter(Webinar.id == webinar_id).first()
    if not webinar:
        raise HTTPException(status_code=404, detail="Вебинар не найден")

    start_dt = datetime.fromisoformat(f"{webinar.date}T{webinar.time}")
    end_dt = start_dt + timedelta(minutes=webinar.duration)

    ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Webinar App//NONSGML v1.0//EN
BEGIN:VEVENT
UID:{webinar.id}@webinar-app
DTSTAMP:{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}
DTSTART:{start_dt.strftime('%Y%m%dT%H%M%S')}
DTEND:{end_dt.strftime('%Y%m%dT%H%M%S')}
SUMMARY:{webinar.title}
DESCRIPTION:{webinar.description[:500]}
{f'URL:{webinar.link}' if webinar.link else ''}
END:VEVENT
END:VCALENDAR"""

    return Response(
        content=ics_content,
        media_type="text/calendar",
        headers={"Content-Disposition": f'attachment; filename="{webinar.title}.ics"'}
    )


# ==================== ADMIN AUTH ROUTES ====================

@app.get("/admin/login", response_class=HTMLResponse)
def admin_login_page(request: Request):
    if get_current_admin(request):
        return RedirectResponse(url="/admin", status_code=303)
    return templates.TemplateResponse("admin/login.html", {"request": request})


@app.post("/admin/login")
def admin_login(request: Request, password: str = Form(...)):
    if verify_password(password):
        response = RedirectResponse(url="/admin", status_code=303)
        token = create_session_token()
        response.set_cookie(
            key=COOKIE_NAME,
            value=token,
            max_age=MAX_AGE,
            httponly=True,
            samesite="lax"
        )
        return response
    return templates.TemplateResponse("admin/login.html", {
        "request": request,
        "error": "Неверный пароль"
    })


@app.get("/admin/logout")
def admin_logout():
    response = RedirectResponse(url="/admin/login", status_code=303)
    response.delete_cookie(COOKIE_NAME)
    return response


# ==================== ADMIN ROUTES ====================

def check_admin(request: Request):
    if not get_current_admin(request):
        raise HTTPException(status_code=303, headers={"Location": "/admin/login"})


@app.get("/admin", response_class=HTMLResponse)
def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    if not get_current_admin(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    webinars = db.query(Webinar).order_by(Webinar.date.desc(), Webinar.time.desc()).all()
    return templates.TemplateResponse("admin/dashboard.html", {
        "request": request,
        "webinars": webinars
    })


@app.get("/admin/webinars/new", response_class=HTMLResponse)
def admin_new_webinar_page(request: Request):
    if not get_current_admin(request):
        return RedirectResponse(url="/admin/login", status_code=303)
    return templates.TemplateResponse("admin/webinar_form.html", {
        "request": request,
        "webinar": None
    })


@app.post("/admin/webinars")
def admin_create_webinar(
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    date: str = Form(...),
    time: str = Form(...),
    duration: int = Form(...),
    max_participants: Optional[int] = Form(None),
    link: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    if not get_current_admin(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    webinar = Webinar(
        title=title.strip(),
        description=description.strip(),
        date=date,
        time=time,
        duration=duration,
        max_participants=max_participants if max_participants else None,
        link=link.strip() if link else None
    )
    db.add(webinar)
    db.commit()

    return RedirectResponse(url="/admin", status_code=303)


@app.get("/admin/webinars/{webinar_id}/edit", response_class=HTMLResponse)
def admin_edit_webinar_page(request: Request, webinar_id: int, db: Session = Depends(get_db)):
    if not get_current_admin(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    webinar = db.query(Webinar).filter(Webinar.id == webinar_id).first()
    if not webinar:
        raise HTTPException(status_code=404, detail="Вебинар не найден")

    return templates.TemplateResponse("admin/webinar_form.html", {
        "request": request,
        "webinar": webinar
    })


@app.post("/admin/webinars/{webinar_id}")
def admin_update_webinar(
    request: Request,
    webinar_id: int,
    title: str = Form(...),
    description: str = Form(...),
    date: str = Form(...),
    time: str = Form(...),
    duration: int = Form(...),
    max_participants: Optional[int] = Form(None),
    link: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    if not get_current_admin(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    webinar = db.query(Webinar).filter(Webinar.id == webinar_id).first()
    if not webinar:
        raise HTTPException(status_code=404, detail="Вебинар не найден")

    webinar.title = title.strip()
    webinar.description = description.strip()
    webinar.date = date
    webinar.time = time
    webinar.duration = duration
    webinar.max_participants = max_participants if max_participants else None
    webinar.link = link.strip() if link else None

    db.commit()

    return RedirectResponse(url="/admin", status_code=303)


@app.delete("/admin/webinars/{webinar_id}", response_class=HTMLResponse)
def admin_delete_webinar(
    request: Request,
    webinar_id: int,
    db: Session = Depends(get_db)
):
    if not get_current_admin(request):
        raise HTTPException(status_code=401)

    webinar = db.query(Webinar).filter(Webinar.id == webinar_id).first()
    if not webinar:
        raise HTTPException(status_code=404, detail="Вебинар не найден")

    db.delete(webinar)
    db.commit()

    return ""  # HTMX will remove the row


@app.get("/admin/webinars/{webinar_id}", response_class=HTMLResponse)
def admin_webinar_registrations(
    request: Request,
    webinar_id: int,
    db: Session = Depends(get_db)
):
    if not get_current_admin(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    webinar = db.query(Webinar).filter(Webinar.id == webinar_id).first()
    if not webinar:
        raise HTTPException(status_code=404, detail="Вебинар не найден")

    registrations = db.query(Registration).filter(
        Registration.webinar_id == webinar_id
    ).order_by(Registration.created_at.desc()).all()

    return templates.TemplateResponse("admin/registrations.html", {
        "request": request,
        "webinar": webinar,
        "registrations": registrations
    })


@app.get("/admin/webinars/{webinar_id}/export")
def admin_export_csv(
    request: Request,
    webinar_id: int,
    db: Session = Depends(get_db)
):
    if not get_current_admin(request):
        raise HTTPException(status_code=401)

    webinar = db.query(Webinar).filter(Webinar.id == webinar_id).first()
    if not webinar:
        raise HTTPException(status_code=404, detail="Вебинар не найден")

    registrations = db.query(Registration).filter(
        Registration.webinar_id == webinar_id
    ).order_by(Registration.created_at).all()

    output = io.StringIO()
    # UTF-8 BOM for Excel compatibility
    output.write('\ufeff')

    writer = csv.writer(output)
    writer.writerow(["Имя", "Email", "Дата регистрации"])

    for reg in registrations:
        writer.writerow([
            reg.name,
            reg.email,
            reg.created_at.strftime("%Y-%m-%d %H:%M") if reg.created_at else ""
        ])

    content = output.getvalue()

    return Response(
        content=content.encode('utf-8'),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{webinar.title}_participants.csv"'
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
