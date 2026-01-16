from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
from bson.objectid import ObjectId
from db import get_db
import os

def create_app() -> Flask:
    load_dotenv()
    app = Flask(__name__)
    app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev_secret_key_change_me")

    @app.route("/")
    def home():
        return redirect(url_for("list_catequizados"))

    @app.route("/catequizados")
    def list_catequizados():
        db = get_db()
        catequizados = list(db.catequizados.find().sort("created_at", -1))
        return render_template("lista.html", catequizados=catequizados)

    @app.route("/catequizados/nuevo", methods=["GET", "POST"])
    def create_catequizado():
        if request.method == "POST":
            data = {
                "nombres": request.form.get("nombres", "").strip(),
                "apellidos": request.form.get("apellidos", "").strip(),
                "documentoIdentidad": request.form.get("documentoIdentidad", "").strip(),
                "fechaNacimiento": request.form.get("fechaNacimiento", "").strip(),
                "feBautismoEntregada": True if request.form.get("feBautismoEntregada") == "1" else False,
            }

            if not data["nombres"] or not data["apellidos"] or not data["documentoIdentidad"]:
                flash("Completa nombres, apellidos y documento de identidad.", "warning")
                return redirect(url_for("create_catequizado"))

            try:
                db = get_db()
                if db.catequizados.find_one({"documentoIdentidad": data["documentoIdentidad"]}):
                    flash("Ya existe un catequizado con ese documento de identidad.", "warning")
                    return redirect(url_for("create_catequizado"))

                from datetime import datetime
                data["created_at"] = datetime.utcnow()
                db.catequizados.insert_one(data)
                flash("Registro creado correctamente (MongoDB).", "success")
                return redirect(url_for("list_catequizados"))
            except Exception as e:
                flash(f"Error al guardar en MongoDB: {e}", "danger")
                return redirect(url_for("create_catequizado"))

        return render_template("registro.html")

    @app.route("/catequizados/<id>/editar", methods=["GET", "POST"])
    def edit_catequizado(id: str):
        db = get_db()
        try:
            catequizado = db.catequizados.find_one({"_id": ObjectId(id)})
        except Exception:
            catequizado = None

        if not catequizado:
            flash("Registro no encontrado.", "warning")
            return redirect(url_for("list_catequizados"))

        if request.method == "POST":
            update = {
                "nombres": request.form.get("nombres", "").strip(),
                "apellidos": request.form.get("apellidos", "").strip(),
                "documentoIdentidad": request.form.get("documentoIdentidad", "").strip(),
                "fechaNacimiento": request.form.get("fechaNacimiento", "").strip(),
                "feBautismoEntregada": True if request.form.get("feBautismoEntregada") == "1" else False,
            }

            if not update["nombres"] or not update["apellidos"] or not update["documentoIdentidad"]:
                flash("Completa nombres, apellidos y documento de identidad.", "warning")
                return redirect(url_for("edit_catequizado", id=id))

            try:
                dup = db.catequizados.find_one({
                    "documentoIdentidad": update["documentoIdentidad"],
                    "_id": {"$ne": ObjectId(id)}
                })
                if dup:
                    flash("Otro registro ya usa ese documento de identidad.", "warning")
                    return redirect(url_for("edit_catequizado", id=id))

                db.catequizados.update_one({"_id": ObjectId(id)}, {"$set": update})
                flash("Registro actualizado correctamente.", "success")
                return redirect(url_for("list_catequizados"))
            except Exception as e:
                flash(f"Error al actualizar: {e}", "danger")
                return redirect(url_for("edit_catequizado", id=id))

        return render_template("editar.html", catequizado=catequizado)

    @app.route("/catequizados/<id>/eliminar", methods=["POST"])
    def delete_catequizado(id: str):
        db = get_db()
        try:
            result = db.catequizados.delete_one({"_id": ObjectId(id)})
            if result.deleted_count == 1:
                flash("Registro eliminado correctamente.", "success")
            else:
                flash("No se pudo eliminar: registro no encontrado.", "warning")
        except Exception as e:
            flash(f"Error al eliminar: {e}", "danger")
        return redirect(url_for("list_catequizados"))

    @app.route("/reportes", methods=["GET"])
    def reportes():
        db = get_db()
        total = db.catequizados.count_documents({})
        con_fe = db.catequizados.count_documents({"feBautismoEntregada": True})
        sin_fe = db.catequizados.count_documents({"feBautismoEntregada": False})

        q = request.args.get("q", "").strip()
        encontrado = None
        if q:
            encontrado = db.catequizados.find_one({"documentoIdentidad": q})

        return render_template("reportes.html", total=total, con_fe=con_fe, sin_fe=sin_fe, q=q, encontrado=encontrado)

    return app

if __name__ == "__main__":
    create_app().run(debug=True)
