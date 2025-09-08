import os
from datetime import date
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, IntegerField, FloatField, TextAreaField
from wtforms.validators import DataRequired, Email, Optional
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import create_engine, select, Integer, Text, String, Float, ForeignKey, Date
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped, relationship, Session
from dotenv import load_dotenv

load_dotenv()

class Base(DeclarativeBase):
    pass

# ---------- Models ----------
class User(Base, UserMixin):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), default="مدير")

    def get_id(self):
        return str(self.id)

class Patient(Base):
    __tablename__ = "patients"
    patient_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255))
    birth_date: Mapped[str] = mapped_column(String(20), nullable=True)
    gender: Mapped[str] = mapped_column(String(20), nullable=True)
    phone: Mapped[str] = mapped_column(String(50), nullable=True)
    email: Mapped[str] = mapped_column(String(255), nullable=True)
    address: Mapped[str] = mapped_column(String(255), nullable=True)
    medical_notes: Mapped[str] = mapped_column(Text, nullable=True)
    external_id: Mapped[str] = mapped_column(String(100), nullable=True)

class Tooth(Base):
    __tablename__ = "teeth"
    fdi: Mapped[int] = mapped_column(Integer, primary_key=True)
    label: Mapped[str] = mapped_column(String(255))

class Procedure(Base):
    __tablename__ = "procedures"
    procedure_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    default_price: Mapped[float] = mapped_column(Float, default=0)
    est_duration_min: Mapped[int] = mapped_column(Integer, default=0)

class Visit(Base):
    __tablename__ = "visits"
    visit_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.patient_id"))
    visit_date: Mapped[str] = mapped_column(String(20))
    provider: Mapped[str] = mapped_column(String(255), nullable=True)
    chief_complaint: Mapped[str] = mapped_column(String(255), nullable=True)
    general_dx: Mapped[str] = mapped_column(String(255), nullable=True)
    initial_plan: Mapped[str] = mapped_column(String(255), nullable=True)
    systemic_notes: Mapped[str] = mapped_column(String(255), nullable=True)
    notes: Mapped[str] = mapped_column(Text, nullable=True)

class Treatment(Base):
    __tablename__ = "treatments"
    treatment_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    visit_id: Mapped[str] = mapped_column(ForeignKey("visits.visit_id"))
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.patient_id"))
    fdi: Mapped[int] = mapped_column(ForeignKey("teeth.fdi"))
    procedure_id: Mapped[str] = mapped_column(ForeignKey("procedures.procedure_id"))
    pre_tooth_status: Mapped[str] = mapped_column(String(255), nullable=True)
    details: Mapped[str] = mapped_column(Text, nullable=True)
    anesthesia: Mapped[str] = mapped_column(String(255), nullable=True)
    qty_surfaces: Mapped[str] = mapped_column(String(255), nullable=True)
    agreed_price: Mapped[float] = mapped_column(Float, default=0)
    discount: Mapped[float] = mapped_column(Float, default=0)
    total_after_discount: Mapped[float] = mapped_column(Float, default=0)
    provider: Mapped[str] = mapped_column(String(255), nullable=True)

class Payment(Base):
    __tablename__ = "payments"
    payment_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.patient_id"))
    visit_id: Mapped[str] = mapped_column(ForeignKey("visits.visit_id"), nullable=True)
    pay_date: Mapped[str] = mapped_column(String(20))
    method: Mapped[str] = mapped_column(String(50), nullable=True)
    amount: Mapped[float] = mapped_column(Float, default=0)
    currency: Mapped[str] = mapped_column(String(10), default="TRY")
    notes: Mapped[str] = mapped_column(Text, nullable=True)

class File(Base):
class Appointment(Base):
    __tablename__ = "appointments"
    appointment_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.patient_id"))
    appt_date: Mapped[str] = mapped_column(String(10))   # YYYY-MM-DD
    appt_time: Mapped[str] = mapped_column(String(5))    # HH:MM
    provider: Mapped[str] = mapped_column(String(255), nullable=True)
    reason: Mapped[str] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="محجوز")  # محجوز/ملغى/تم

    __tablename__ = "files"
    file_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.patient_id"))
    visit_id: Mapped[str] = mapped_column(ForeignKey("visits.visit_id"), nullable=True)
    file_type: Mapped[str] = mapped_column(String(50), nullable=True)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    link_or_path: Mapped[str] = mapped_column(String(255), nullable=True)

def create_app():
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    ALLOWED_EXTENSIONS = {"png","jpg","jpeg","gif","pdf","bmp","tif","tiff"}
    def allowed_file(filename):
        return "." in filename and filename.rsplit(".",1)[1].lower() in ALLOWED_EXTENSIONS

    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "dev-secret")
    db_url = os.getenv("DATABASE_URL", "sqlite:///dental_clinic.sqlite")
    app.config["DATABASE_URL"] = db_url

    engine = create_engine(db_url, echo=False, future=True)
    Base.metadata.create_all(engine)

    # Seed reference data if empty
    with Session(engine) as s:
        if s.query(Procedure).count() == 0:
            s.add_all([
                Procedure(procedure_id="CONS", name="استشارة/فحص", default_price=0, est_duration_min=15),
                Procedure(procedure_id="FILM", name="أشعة/صورة", default_price=0, est_duration_min=10),
                Procedure(procedure_id="FILL", name="حشوة كومبوزيت", default_price=1200, est_duration_min=40),
                Procedure(procedure_id="ROOT", name="علاج عصب", default_price=3500, est_duration_min=90),
                Procedure(procedure_id="CROWN", name="تلبيسة زركون", default_price=4500, est_duration_min=60),
                Procedure(procedure_id="EXTR", name="قلع سن", default_price=1500, est_duration_min=30),
                Procedure(procedure_id="IMPL", name="زرعة سنية", default_price=12000, est_duration_min=75),
            ])
        if s.query(Tooth).count() == 0:
            fdi_map = [
                11,12,13,14,15,16,17,18, 21,22,23,24,25,26,27,28,
                31,32,33,34,35,36,37,38, 41,42,43,44,45,46,47,48
            ]
            for v in fdi_map:
                s.add(Tooth(fdi=v, label=f"سن FDI {v}"))
        if s.query(User).count() == 0:
            admin_email = os.getenv("ADMIN_EMAIL","admin@clinic.local")
            admin_pw = os.getenv("ADMIN_PASSWORD","admin123")
            s.add(User(email=admin_email, password_hash=generate_password_hash(admin_pw), name="المدير"))
        s.commit()

    # ---------- Auth ----------
    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        with Session(engine) as s:
            return s.get(User, int(user_id))

    class LoginForm(FlaskForm):
        email = StringField("البريد الإلكتروني", validators=[DataRequired(), Email()])
        password = PasswordField("كلمة المرور", validators=[DataRequired()])
        submit = SubmitField("تسجيل الدخول")

    # ---------- Routes ----------
    @app.route("/", methods=["GET"])
    @login_required
    def index():
        return render_template("index.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        form = LoginForm()
        if form.validate_on_submit():
            with Session(engine) as s:
                user = s.query(User).filter_by(email=form.email.data).first()
                if user and check_password_hash(user.password_hash, form.password.data):
                    login_user(user)
                    return redirect(url_for("index"))
                flash("بيانات الدخول غير صحيحة", "danger")
        return render_template("login.html", form=form)

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))

    # ------ Patients (list/create) ------
    class PatientForm(FlaskForm):
        patient_id = StringField("معرّف المريض", validators=[DataRequired()])
        full_name = StringField("الاسم الكامل", validators=[DataRequired()])
        birth_date = StringField("تاريخ الميلاد (YYYY-MM-DD)", validators=[Optional()])
        gender = SelectField("الجنس", choices=[("",""),("ذكر","ذكر"),("أنثى","أنثى")])
        phone = StringField("الهاتف", validators=[Optional()])
        email = StringField("بريد إلكتروني", validators=[Optional(), Email()])
        address = StringField("العنوان", validators=[Optional()])
        medical_notes = TextAreaField("ملاحظات طبية/تحسس", validators=[Optional()])
        external_id = StringField("رقم ملف/هوية", validators=[Optional()])
        submit = SubmitField("حفظ")

    
    class FileUploadForm(FlaskForm):
        file_id = StringField("معرّف الملف", validators=[DataRequired()])
        patient_id = StringField("معرّف المريض", validators=[DataRequired()])
        visit_id = StringField("معرّف الزيارة", validators=[Optional()])
        file_type = SelectField("نوع الملف", choices=[("صورة","صورة"),("أشعة","أشعة"),("مستند","مستند")])
        description = StringField("الوصف", validators=[Optional()])
        submit = SubmitField("رفع الملف")

    class AppointmentForm(FlaskForm):
        appointment_id = StringField("معرّف الموعد", validators=[DataRequired()])
        patient_id = StringField("معرّف المريض", validators=[DataRequired()])
        appt_date = StringField("تاريخ الموعد (YYYY-MM-DD)", validators=[DataRequired()])
        appt_time = StringField("الوقت (HH:MM)", validators=[DataRequired()])
        provider = StringField("الطبيب/المعالج", validators=[Optional()])
        reason = StringField("السبب/الخدمة", validators=[Optional()])
        status = SelectField("الحالة", choices=[("محجوز","محجوز"),("تم","تم"),("ملغى","ملغى")])
        submit = SubmitField("حفظ الموعد")

    @app.route("/patients", methods=["GET","POST"])
    @login_required
    def patients():
        form = PatientForm()
        if form.validate_on_submit():
            with Session(engine) as s:
                if s.get(Patient, form.patient_id.data):
                    flash("المعرّف مستخدم مسبقًا", "warning")
                else:
                    s.add(Patient(
                        patient_id=form.patient_id.data,
                        full_name=form.full_name.data,
                        birth_date=form.birth_date.data,
                        gender=form.gender.data,
                        phone=form.phone.data,
                        email=form.email.data,
                        address=form.address.data,
                        medical_notes=form.medical_notes.data,
                        external_id=form.external_id.data,
                    ))
                    s.commit()
                    flash("تم حفظ المريض", "success")
            return redirect(url_for("patients"))
        # list
        with Session(engine) as s:
            rows = s.query(Patient).order_by(Patient.full_name).all()
        return render_template("patients.html", form=form, rows=rows)

    # ------ Visits quick create ------
    class VisitForm(FlaskForm):
        visit_id = StringField("معرّف الزيارة", validators=[DataRequired()])
        patient_id = StringField("معرّف المريض", validators=[DataRequired()])
        visit_date = StringField("تاريخ الزيارة (YYYY-MM-DD)", validators=[DataRequired()])
        provider = StringField("الطبيب/المعالج", validators=[Optional()])
        chief_complaint = StringField("الشكوى الرئيسية", validators=[Optional()])
        general_dx = StringField("التشخيص العام", validators=[Optional()])
        initial_plan = StringField("خطة العلاج المبدئية", validators=[Optional()])
        systemic_notes = StringField("ضغط/سكري/أدوية", validators=[Optional()])
        notes = TextAreaField("ملاحظات", validators=[Optional()])
        submit = SubmitField("حفظ")

    @app.route("/visits", methods=["GET","POST"])
    @login_required
    def visits():
        form = VisitForm()
        if form.validate_on_submit():
            with Session(engine) as s:
                if s.get(Visit, form.visit_id.data):
                    flash("المعرّف مستخدم مسبقًا", "warning")
                else:
                    s.add(Visit(
                        visit_id=form.visit_id.data,
                        patient_id=form.patient_id.data,
                        visit_date=form.visit_date.data,
                        provider=form.provider.data,
                        chief_complaint=form.chief_complaint.data,
                        general_dx=form.general_dx.data,
                        initial_plan=form.initial_plan.data,
                        systemic_notes=form.systemic_notes.data,
                        notes=form.notes.data,
                    ))
                    s.commit()
                    flash("تم حفظ الزيارة", "success")
            return redirect(url_for("visits"))
        with Session(engine) as s:
            rows = s.query(Visit).order_by(Visit.visit_date.desc()).all()
        return render_template("visits.html", form=form, rows=rows)

    # ------ Treatments quick create ------
    class TreatmentForm(FlaskForm):
        treatment_id = StringField("معرّف العلاج", validators=[DataRequired()])
        visit_id = StringField("معرّف الزيارة", validators=[DataRequired()])
        patient_id = StringField("معرّف المريض", validators=[DataRequired()])
        fdi = IntegerField("رقم السن (FDI)", validators=[DataRequired()])
        procedure_id = StringField("معرّف الإجراء", validators=[DataRequired()])
        pre_tooth_status = StringField("حالة السن قبل", validators=[Optional()])
        details = TextAreaField("تفاصيل/ملاحظات", validators=[Optional()])
        anesthesia = StringField("التخدير", validators=[Optional()])
        qty_surfaces = StringField("الكمية/الأسطح", validators=[Optional()])
        agreed_price = FloatField("السعر المتفق", validators=[Optional()])
        discount = FloatField("الخصم", validators=[Optional()])
        total_after_discount = FloatField("الإجمالي (بعد الخصم)", validators=[Optional()])
        provider = StringField("الطبيب المنفّذ", validators=[Optional()])
        submit = SubmitField("حفظ")

    @app.route("/treatments", methods=["GET","POST"])
    @login_required
    def treatments():
        form = TreatmentForm()
        if form.validate_on_submit():
            with Session(engine) as s:
                if s.get(Treatment, form.treatment_id.data):
                    flash("المعرّف مستخدم مسبقًا", "warning")
                else:
                    s.add(Treatment(
                        treatment_id=form.treatment_id.data,
                        visit_id=form.visit_id.data,
                        patient_id=form.patient_id.data,
                        fdi=form.fdi.data,
                        procedure_id=form.procedure_id.data,
                        pre_tooth_status=form.pre_tooth_status.data,
                        details=form.details.data,
                        anesthesia=form.anesthesia.data,
                        qty_surfaces=form.qty_surfaces.data,
                        agreed_price=form.agreed_price.data or 0,
                        discount=form.discount.data or 0,
                        total_after_discount=form.total_after_discount.data or 0,
                        provider=form.provider.data,
                    ))
                    s.commit()
                    flash("تم حفظ العلاج", "success")
            return redirect(url_for("treatments"))
        with Session(engine) as s:
            rows = s.query(Treatment).order_by(Treatment.treatment_id.desc()).all()
        return render_template("treatments.html", form=form, rows=rows)

    # ------ Payments quick create ------
    class PaymentForm(FlaskForm):
        payment_id = StringField("معرّف الدفعة", validators=[DataRequired()])
        patient_id = StringField("معرّف المريض", validators=[DataRequired()])
        visit_id = StringField("معرّف الزيارة", validators=[Optional()])
        pay_date = StringField("تاريخ الدفع (YYYY-MM-DD)", validators=[DataRequired()])
        method = StringField("الطريقة (نقد/بطاقة/تحويل)", validators=[Optional()])
        amount = FloatField("المبلغ", validators=[DataRequired()])
        currency = StringField("العملة", validators=[Optional()])
        notes = TextAreaField("ملاحظات", validators=[Optional()])
        submit = SubmitField("حفظ")

    @app.route("/payments", methods=["GET","POST"])
    @login_required
    def payments():
        form = PaymentForm()
        if form.validate_on_submit():
            with Session(engine) as s:
                if s.get(Payment, form.payment_id.data):
                    flash("المعرّف مستخدم مسبقًا", "warning")
                else:
                    s.add(Payment(
                        payment_id=form.payment_id.data,
                        patient_id=form.patient_id.data,
                        visit_id=form.visit_id.data or None,
                        pay_date=form.pay_date.data,
                        method=form.method.data,
                        amount=form.amount.data,
                        currency=form.currency.data or "TRY",
                        notes=form.notes.data,
                    ))
                    s.commit()
                    flash("تم حفظ الدفعة", "success")
            return redirect(url_for("payments"))
        with Session(engine) as s:
            rows = s.query(Payment).order_by(Payment.pay_date.desc()).all()
        return render_template("payments.html", form=form, rows=rows)

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)

    @app.route("/files", methods=["GET","POST"])
    @login_required
    def files_page():
        form = FileUploadForm()
        if request.method == "POST":
            if form.validate_on_submit() and "file" in request.files:
                f = request.files["file"]
                if f and allowed_file(f.filename):
                    # safe name
                    filename = f.filename
                    save_path = os.path.join(UPLOAD_FOLDER, filename)
                    # avoid overwrite by adding suffix
                    base, ext = os.path.splitext(filename)
                    i = 1
                    while os.path.exists(save_path):
                        filename = f"{base}_{i}{ext}"
                        save_path = os.path.join(UPLOAD_FOLDER, filename)
                        i += 1
                    f.save(save_path)
                    link = f"/static/uploads/{filename}"
                    with Session(engine) as s:
                        if s.get(File, form.file_id.data):
                            flash("المعرّف مستخدم مسبقًا", "warning")
                        else:
                            s.add(File(
                                file_id=form.file_id.data,
                                patient_id=form.patient_id.data,
                                visit_id=form.visit_id.data or None,
                                file_type=form.file_type.data,
                                description=form.description.data,
                                link_or_path=link
                            ))
                            s.commit()
                            flash("تم رفع الملف وحفظه", "success")
                    return redirect(url_for("files_page"))
                else:
                    flash("صيغة الملف غير مسموحة", "danger")
        with Session(engine) as s:
            rows = s.query(File).order_by(File.file_id.desc()).all()
        return render_template("files.html", form=form, rows=rows)

    @app.route("/appointments", methods=["GET","POST"])
    @login_required
    def appointments():
        form = AppointmentForm()
        if form.validate_on_submit():
            with Session(engine) as s:
                if s.get(Appointment, form.appointment_id.data):
                    flash("المعرّف مستخدم مسبقًا", "warning")
                else:
                    s.add(Appointment(
                        appointment_id=form.appointment_id.data,
                        patient_id=form.patient_id.data,
                        appt_date=form.appt_date.data,
                        appt_time=form.appt_time.data,
                        provider=form.provider.data,
                        reason=form.reason.data,
                        status=form.status.data
                    ))
                    s.commit()
                    flash("تم حفظ الموعد", "success")
            return redirect(url_for("appointments"))
        with Session(engine) as s:
            rows = s.query(Appointment).order_by(Appointment.appt_date.desc(), Appointment.appt_time.desc()).all()
        return render_template("appointments.html", form=form, rows=rows)
