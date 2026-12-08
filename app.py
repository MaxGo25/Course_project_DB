import pymysql
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "transport_coursework_secret_key"

# Налаштування підключення до вашої бази MySQL (змініть password, якщо встановлено пароль)
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "sql26unik",
    "database": "transport_company_db",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
}


def get_db():
    return pymysql.connect(**DB_CONFIG)


# Метадані всіх 10 таблиць для універсальної генерації таблиць та форм (CRUD)
TABLES_META = {
    "shipments": {
        "title": "Перевезення",
        "pk": "shipment_id",
        "icon": "bi-box-seam",
        "fields": [
            {
                "name": "customer_id",
                "label": "Клієнт",
                "type": "fk",
                "ref_table": "customers",
                "ref_pk": "customer_id",
                "ref_display": "full_name",
                "required": True,
            },
            {
                "name": "driver_id",
                "label": "Водій",
                "type": "fk",
                "ref_table": "employees",
                "ref_pk": "employee_id",
                "ref_display": "CONCAT(first_name, ' ', last_name)",
                "required": True,
            },
            {
                "name": "vehicle_id",
                "label": "Транспортний засіб",
                "type": "fk",
                "ref_table": "vehicles",
                "ref_pk": "vehicle_id",
                "ref_display": "CONCAT(model, ' (', plate_number, ')')",
                "required": True,
            },
            {
                "name": "route_id",
                "label": "Маршрут",
                "type": "fk",
                "ref_table": "routes",
                "ref_pk": "route_id",
                "ref_display": "CONCAT(city_from, ' — ', city_to)",
                "required": True,
            },
            {
                "name": "cargo_category_id",
                "label": "Категорія вантажу",
                "type": "fk",
                "ref_table": "cargo_categories",
                "ref_pk": "cargo_category_id",
                "ref_display": "category_name",
                "required": True,
            },
            {
                "name": "status_id",
                "label": "Статус",
                "type": "fk",
                "ref_table": "order_statuses",
                "ref_pk": "status_id",
                "ref_display": "status_name",
                "required": True,
            },
            {"name": "cargo_description", "label": "Опис вантажу", "type": "text", "required": True},
            {"name": "weight_kg", "label": "Вага (кг)", "type": "decimal", "required": True},
            {"name": "start_date", "label": "Дата відправлення", "type": "date", "required": True},
            {"name": "end_date", "label": "Дата прибуття", "type": "date", "required": False},
            {"name": "price", "label": "Вартість (грн)", "type": "decimal", "required": True},
        ],
    },
    "customers": {
        "title": "Клієнти",
        "pk": "customer_id",
        "icon": "bi-people",
        "fields": [
            {"name": "full_name", "label": "Клієнт / Назва компанії", "type": "text", "required": True},
            {"name": "phone", "label": "Телефон", "type": "text", "required": True},
            {"name": "email", "label": "Email", "type": "email", "required": False},
        ],
    },
    "vehicles": {
        "title": "Транспортні засоби",
        "pk": "vehicle_id",
        "icon": "bi-truck",
        "fields": [
            {"name": "plate_number", "label": "Номерний знак", "type": "text", "required": True},
            {"name": "model", "label": "Модель", "type": "text", "required": True},
            {
                "name": "vehicle_type_id",
                "label": "Тип транспорту",
                "type": "fk",
                "ref_table": "vehicle_types",
                "ref_pk": "vehicle_type_id",
                "ref_display": "type_name",
                "required": True,
            },
        ],
    },
    "employees": {
        "title": "Співробітники",
        "pk": "employee_id",
        "icon": "bi-person-badge",
        "fields": [
            {"name": "first_name", "label": "Ім'я", "type": "text", "required": True},
            {"name": "last_name", "label": "Прізвище", "type": "text", "required": True},
            {
                "name": "position_id",
                "label": "Посада",
                "type": "fk",
                "ref_table": "positions",
                "ref_pk": "position_id",
                "ref_display": "position_name",
                "required": True,
            },
            {"name": "phone", "label": "Телефон", "type": "text", "required": True},
        ],
    },
    "payments": {
        "title": "Платежі",
        "pk": "payment_id",
        "icon": "bi-credit-card",
        "fields": [
            {
                "name": "shipment_id",
                "label": "Перевезення",
                "type": "fk",
                "ref_table": "shipments",
                "ref_pk": "shipment_id",
                "ref_display": "CONCAT('Рейс #', shipment_id, ' — ', cargo_description)",
                "required": True,
            },
            {"name": "payment_date", "label": "Дата оплати", "type": "date", "required": True},
            {"name": "amount", "label": "Сума (грн)", "type": "decimal", "required": True},
            {
                "name": "payment_method",
                "label": "Спосіб оплати",
                "type": "select",
                "options": ["Безготівковий розрахунок", "Картка", "Готівка"],
                "required": True,
            },
        ],
    },
    "routes": {
        "title": "Маршрути",
        "pk": "route_id",
        "icon": "bi-signpost-split",
        "fields": [
            {"name": "city_from", "label": "Місто відправлення", "type": "text", "required": True},
            {"name": "city_to", "label": "Місто призначення", "type": "text", "required": True},
            {"name": "distance_km", "label": "Відстань (км)", "type": "number", "required": True},
        ],
    },
    "vehicle_types": {
        "title": "Типи транспорту",
        "pk": "vehicle_type_id",
        "icon": "bi-truck-flatbed",
        "fields": [
            {"name": "type_name", "label": "Назва типу", "type": "text", "required": True},
            {"name": "max_weight_kg", "label": "Вантажопідйомність (кг)", "type": "number", "required": True},
        ],
    },
    "cargo_categories": {
        "title": "Категорії вантажів",
        "pk": "cargo_category_id",
        "icon": "bi-tags",
        "fields": [
            {"name": "category_name", "label": "Назва категорії", "type": "text", "required": True},
        ],
    },
    "positions": {
        "title": "Посади",
        "pk": "position_id",
        "icon": "bi-briefcase",
        "fields": [
            {"name": "position_name", "label": "Назва посади", "type": "text", "required": True},
            {"name": "salary", "label": "Базова ставка (грн)", "type": "decimal", "required": True},
        ],
    },
    "order_statuses": {
        "title": "Статуси перевезень",
        "pk": "status_id",
        "icon": "bi-flag",
        "fields": [
            {"name": "status_name", "label": "Назва статусу", "type": "text", "required": True},
        ],
    },
}


@app.context_processor
def inject_tables():
    return {"all_tables": TABLES_META}


@app.route("/")
def index():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS cnt FROM shipments")
            shipments_count = cur.fetchone()["cnt"]

            cur.execute("SELECT COUNT(*) AS cnt FROM customers")
            customers_count = cur.fetchone()["cnt"]

            cur.execute("SELECT COUNT(*) AS cnt FROM vehicles")
            vehicles_count = cur.fetchone()["cnt"]

            cur.execute("""
                SELECT s.shipment_id,
                       c.full_name AS customer,
                       CONCAT(e.first_name, ' ', e.last_name) AS driver,
                       s.start_date,
                       s.price,
                       os.status_name AS status
                FROM shipments s
                LEFT JOIN customers c ON s.customer_id = c.customer_id
                LEFT JOIN employees e ON s.driver_id = e.employee_id
                LEFT JOIN order_statuses os ON s.status_id = os.status_id
                ORDER BY s.shipment_id DESC
                LIMIT 5
            """)
            recent_shipments = cur.fetchall()

            cur.execute("""
                SELECT DATE_FORMAT(start_date, '%Y-%m') AS month,
                       ROUND(SUM(price), 2) AS revenue
                FROM shipments
                GROUP BY DATE_FORMAT(start_date, '%Y-%m')
                ORDER BY month
            """)
            monthly_rows = cur.fetchall()
            months = [r["month"] for r in monthly_rows]
            revenues = [float(r["revenue"] or 0) for r in monthly_rows]
    finally:
        conn.close()

    return render_template(
        "index.html",
        shipments_count=shipments_count,
        customers_count=customers_count,
        vehicles_count=vehicles_count,
        recent_shipments=recent_shipments,
        months=months,
        revenues=revenues,
    )


@app.route("/tables")
def tables_hub():
    conn = get_db()
    counts = {}
    try:
        with conn.cursor() as cur:
            for tbl in TABLES_META:
                cur.execute(f"SELECT COUNT(*) AS cnt FROM `{tbl}`")
                counts[tbl] = cur.fetchone()["cnt"]
    finally:
        conn.close()
    return render_template("tables_hub.html", counts=counts)


@app.route("/table/<table_name>")
def table_view(table_name):
    if table_name not in TABLES_META:
        flash("Таблицю не знайдено", "danger")
        return redirect(url_for("index"))

    meta = TABLES_META[table_name]
    pk = meta["pk"]
    search = request.args.get("q", "").strip()

    select_parts = [f"t.`{pk}` AS id"]
    joins = []
    search_cols = [f"CAST(t.`{pk}` AS CHAR)"]

    for idx, f in enumerate(meta["fields"]):
        if f["type"] == "fk":
            alias = f"j{idx}"
            joins.append(
                f"LEFT JOIN `{f['ref_table']}` {alias} ON t.`{f['name']}` = {alias}.`{f['ref_pk']}`"
            )
            expr = f["ref_display"]
            # Додаємо префікс аліасу до колонок у ref_display
            if expr.startswith("CONCAT("):
                inner = expr[7:-1]
                parts = [p.strip() for p in inner.split(",")]
                prefixed = []
                for p in parts:
                    if p.startswith("'") and p.endswith("'"):
                        prefixed.append(p)
                    else:
                        prefixed.append(f"{alias}.`{p}`")
                col_expr = f"CONCAT({', '.join(prefixed)})"
            else:
                col_expr = f"{alias}.`{expr}`"
            select_parts.append(f"{col_expr} AS `{f['name']}`")
            search_cols.append(f"IFNULL({col_expr}, '')")
        else:
            select_parts.append(f"t.`{f['name']}` AS `{f['name']}`")
            search_cols.append(f"IFNULL(CAST(t.`{f['name']}` AS CHAR), '')")

    sql = f"SELECT {', '.join(select_parts)} FROM `{table_name}` t {' '.join(joins)}"
    params = []
    if search:
        where_clause = " OR ".join([f"{c} LIKE %s" for c in search_cols])
        sql += f" WHERE {where_clause}"
        params = [f"%{search}%"] * len(search_cols)

    sql += f" ORDER BY t.`{pk}` ASC"

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "table_view.html",
        table_name=table_name,
        meta=meta,
        rows=rows,
        search=search,
    )


def load_fk_options(conn, meta):
    fk_options = {}
    with conn.cursor() as cur:
        for f in meta["fields"]:
            if f["type"] == "fk":
                cur.execute(
                    f"SELECT `{f['ref_pk']}` AS id, {f['ref_display']} AS label "
                    f"FROM `{f['ref_table']}` ORDER BY `{f['ref_pk']}` ASC"
                )
                fk_options[f["name"]] = cur.fetchall()
    return fk_options


@app.route("/table/<table_name>/add", methods=["GET", "POST"])
def add_record(table_name):
    if table_name not in TABLES_META:
        return redirect(url_for("index"))

    meta = TABLES_META[table_name]
    conn = get_db()
    try:
        if request.method == "POST":
            cols = []
            vals = []
            for f in meta["fields"]:
                raw = request.form.get(f["name"], "").strip()
                if raw == "" and not f.get("required", True):
                    val = None
                else:
                    val = raw
                cols.append(f"`{f['name']}`")
                vals.append(val)

            placeholders = ", ".join(["%s"] * len(cols))
            sql = f"INSERT INTO `{table_name}` ({', '.join(cols)}) VALUES ({placeholders})"
            with conn.cursor() as cur:
                cur.execute(sql, vals)
            conn.commit()
            flash(f"Запис успішно додано до таблиці «{meta['title']}»!", "success")
            return redirect(url_for("table_view", table_name=table_name))

        fk_options = load_fk_options(conn, meta)
    except pymysql.MySQLError as e:
        conn.rollback()
        flash(f"Помилка бази даних: {e}", "danger")
        fk_options = load_fk_options(conn, meta)
    finally:
        conn.close()

    return render_template(
        "form.html",
        table_name=table_name,
        meta=meta,
        item=None,
        fk_options=fk_options,
        mode="add",
    )


@app.route("/table/<table_name>/edit/<int:record_id>", methods=["GET", "POST"])
def edit_record(table_name, record_id):
    if table_name not in TABLES_META:
        return redirect(url_for("index"))

    meta = TABLES_META[table_name]
    pk = meta["pk"]
    conn = get_db()
    try:
        if request.method == "POST":
            sets = []
            vals = []
            for f in meta["fields"]:
                raw = request.form.get(f["name"], "").strip()
                if raw == "" and not f.get("required", True):
                    val = None
                else:
                    val = raw
                sets.append(f"`{f['name']}` = %s")
                vals.append(val)
            vals.append(record_id)

            sql = f"UPDATE `{table_name}` SET {', '.join(sets)} WHERE `{pk}` = %s"
            with conn.cursor() as cur:
                cur.execute(sql, vals)
            conn.commit()
            flash(f"Запис #{record_id} у таблиці «{meta['title']}» оновлено!", "success")
            return redirect(url_for("table_view", table_name=table_name))

        with conn.cursor() as cur:
            cur.execute(f"SELECT * FROM `{table_name}` WHERE `{pk}` = %s", (record_id,))
            item = cur.fetchone()
        fk_options = load_fk_options(conn, meta)
    except pymysql.MySQLError as e:
        conn.rollback()
        flash(f"Помилка оновлення: {e}", "danger")
        item = None
        fk_options = load_fk_options(conn, meta)
    finally:
        conn.close()

    if not item:
        flash("Запис не знайдено", "warning")
        return redirect(url_for("table_view", table_name=table_name))

    return render_template(
        "form.html",
        table_name=table_name,
        meta=meta,
        item=item,
        fk_options=fk_options,
        mode="edit",
    )


@app.route("/table/<table_name>/delete/<int:record_id>", methods=["POST"])
def delete_record(table_name, record_id):
    if table_name not in TABLES_META:
        return redirect(url_for("index"))

    meta = TABLES_META[table_name]
    pk = meta["pk"]
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(f"DELETE FROM `{table_name}` WHERE `{pk}` = %s", (record_id,))
        conn.commit()
        flash(f"Запис #{record_id} видалено з таблиці «{meta['title']}».", "success")
    except pymysql.err.IntegrityError:
        conn.rollback()
        flash(
            "Неможливо видалити запис: на нього посилаються записи в інших таблицях (цілісність зовнішніх ключів).",
            "danger",
        )
    finally:
        conn.close()

    return redirect(url_for("table_view", table_name=table_name))


@app.route("/reports")
def reports():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            # Звіт 1: Динаміка кількості рейсів та виручки по місяцях
            cur.execute("""
                SELECT DATE_FORMAT(start_date, '%Y-%m') AS month,
                       COUNT(shipment_id) AS trips_count,
                       ROUND(SUM(price), 2) AS total_revenue
                FROM shipments
                GROUP BY DATE_FORMAT(start_date, '%Y-%m')
                ORDER BY month
            """)
            monthly_data = cur.fetchall()

            # Звіт 2: Підсумок виконаних рейсів і виручки по водіях
            cur.execute("""
                SELECT CONCAT(e.first_name, ' ', e.last_name) AS driver,
                       COUNT(s.shipment_id) AS trips_count,
                       ROUND(SUM(s.price), 2) AS total_revenue
                FROM employees e
                JOIN shipments s ON s.driver_id = e.employee_id
                GROUP BY e.employee_id, e.first_name, e.last_name
                ORDER BY total_revenue DESC
            """)
            drivers_data = cur.fetchall()

            # Звіт 3: Підсумок платежів за способами оплати
            cur.execute("""
                SELECT payment_method,
                       COUNT(payment_id) AS payments_count,
                       ROUND(SUM(amount), 2) AS total_paid
                FROM payments
                GROUP BY payment_method
                ORDER BY total_paid DESC
            """)
            payments_data = cur.fetchall()

            # Зведена таблиця деталей перевезень (6 таблиць)
            cur.execute("""
                SELECT s.shipment_id,
                       c.full_name AS customer,
                       CONCAT(e.first_name, ' ', e.last_name) AS driver,
                       CONCAT(v.plate_number, ' / ', v.model) AS vehicle,
                       CONCAT(r.city_from, ' — ', r.city_to) AS route,
                       os.status_name AS status,
                       s.start_date,
                       s.weight_kg,
                       s.price
                FROM shipments s
                LEFT JOIN customers c ON s.customer_id = c.customer_id
                LEFT JOIN employees e ON s.driver_id = e.employee_id
                LEFT JOIN vehicles v ON s.vehicle_id = v.vehicle_id
                LEFT JOIN routes r ON s.route_id = r.route_id
                LEFT JOIN order_statuses os ON s.status_id = os.status_id
                ORDER BY s.shipment_id DESC
                LIMIT 15
            """)
            detailed_shipments = cur.fetchall()
    finally:
        conn.close()

    chart_months = [r["month"] for r in monthly_data]
    chart_revenues = [float(r["total_revenue"] or 0) for r in monthly_data]
    chart_trips = [int(r["trips_count"] or 0) for r in monthly_data]

    chart_drivers = [r["driver"] for r in drivers_data]
    chart_driver_rev = [float(r["total_revenue"] or 0) for r in drivers_data]

    chart_pay_methods = [r["payment_method"] for r in payments_data]
    chart_pay_sums = [float(r["total_paid"] or 0) for r in payments_data]

    return render_template(
        "reports.html",
        monthly_data=monthly_data,
        drivers_data=drivers_data,
        payments_data=payments_data,
        detailed_shipments=detailed_shipments,
        chart_months=chart_months,
        chart_revenues=chart_revenues,
        chart_trips=chart_trips,
        chart_drivers=chart_drivers,
        chart_driver_rev=chart_driver_rev,
        chart_pay_methods=chart_pay_methods,
        chart_pay_sums=chart_pay_sums,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5050)
