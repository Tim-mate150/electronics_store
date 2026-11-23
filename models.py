from db import db


class User(db.Model):
    __tablename__ = 'users_gulunovtg_a_07_24'

    id = db.Column('user_id_gulunovtg_a_07_24', db.Integer, primary_key=True)
    login = db.Column('login_gulunovtg_a_07_24', db.String(50), nullable=False)
    password_hash = db.Column('password_hash_gulunovtg_a_07_24', db.String(255), nullable=False)
    name = db.Column('user_name_gulunovtg_a_07_24', db.String(150), nullable=False)
    phone = db.Column('user_phone_gulunovtg_a_07_24', db.String(20))
    email = db.Column('user_email_gulunovtg_a_07_24', db.String(100), nullable=False)
    role = db.Column('user_role_gulunovtg_a_07_24', db.String(10), nullable=False)
    is_deleted = db.Column('is_deleted_gulunovtg_a_07_24', db.Boolean, nullable=False)


class Supplier(db.Model):
    __tablename__ = 'suppliers_gulunovtg_a_07_24'

    id = db.Column('supplier_id_gulunovtg_a_07_24', db.Integer, primary_key=True)
    name = db.Column('supplier_name_gulunovtg_a_07_24', db.String(150), nullable=False)
    phone = db.Column('supplier_phone_gulunovtg_a_07_24', db.String(20))
    address = db.Column('supplier_address_gulunovtg_a_07_24', db.String(255))
    type = db.Column('supplier_type_gulunovtg_a_07_24', db.String(20), nullable=False)
    is_archived = db.Column('is_deleted_gulunovtg_a_07_24', db.Boolean, nullable=False)