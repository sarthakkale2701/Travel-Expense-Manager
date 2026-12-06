
import streamlit as st
import hashlib
import secrets
from db_connection import get_connection


# Password Hashing
def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return salt + ":" + hashed


# Password Verification
def verify_password(password, stored_password):

    salt, saved_hash = stored_password.split(":")

    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return new_hash == saved_hash


# User Registration
def register_user(full_name, email, password):

    conn = get_connection()

    if conn is None:
        return False, "Database connection failed!"

    cursor = conn.cursor()

    try:
        hashed_password = hash_password(password)

        cursor.execute(
            """
            INSERT INTO users (full_name, email, password)
            VALUES (%s, %s, %s)
            """,
            (full_name, email, hashed_password)
        )

        conn.commit()

        return True, "Registration successful!"

    except Exception as e:
        conn.rollback()
        return False, "Registration failed. Email may already exist."

    finally:
        cursor.close()
        conn.close()


# User Login
def login_user(email, password):

    conn = get_connection()

    if conn is None:
        return None

    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT user_id, full_name, email, password FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        if user and verify_password(password, user[3]):
            return {
                "user_id": user[0],
                "full_name": user[1],
                "email": user[2]
            }

        return None

    finally:
        cursor.close()
        conn.close()
