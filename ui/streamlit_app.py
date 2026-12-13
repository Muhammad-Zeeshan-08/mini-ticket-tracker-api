"""Streamlit frontend for the Mini Ticket Tracker."""
import os
from datetime import datetime

import httpx
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
STATUSES = ["open", "in_progress", "done"]
PRIORITIES = ["low", "medium", "high"]

st.set_page_config(page_title="Mini Ticket Tracker", page_icon="🎫", layout="wide")
st.title("🎫 Mini Task / Ticket Tracker")
st.caption("Create tickets, track their progress, and manage priorities.")

with st.sidebar:
    st.header("Filters")
    status_filter = st.selectbox("Status", ["all"] + STATUSES)
    priority_filter = st.selectbox("Priority", ["all"] + PRIORITIES)
    st.caption(f"API: {API_URL}")
    if st.button("Refresh tickets", use_container_width=True):
        st.rerun()

st.subheader("Create a ticket")
with st.form("create_ticket", clear_on_submit=True):
    title = st.text_input("Title", max_chars=120, placeholder="e.g. Fix login page")
    description = st.text_area("Description", max_chars=500)
    priority = st.selectbox("Priority", PRIORITIES, index=1)
    submitted = st.form_submit_button("Create ticket", type="primary")

    if submitted:
        if not title.strip():
            st.error("Please enter a ticket title.")
        else:
            try:
                response = httpx.post(
                    f"{API_URL}/tickets",
                    json={"title": title, "description": description, "priority": priority},
                    timeout=8.0,
                )
                if response.status_code == 201:
                    st.success("Ticket created successfully.")
                    st.rerun()
                else:
                    st.error(f"Could not create ticket ({response.status_code}): {response.text}")
            except httpx.HTTPError as exc:
                st.error(f"Cannot connect to the API: {exc}")

st.divider()
st.subheader("Tickets")
params = {}
if status_filter != "all":
    params["status"] = status_filter
if priority_filter != "all":
    params["priority"] = priority_filter

try:
    response = httpx.get(f"{API_URL}/tickets", params=params, timeout=8.0)
    response.raise_for_status()
    tickets = response.json()
except httpx.HTTPError as exc:
    st.error(f"Could not load tickets. Make sure FastAPI is running at {API_URL}. Details: {exc}")
    tickets = []

if not tickets:
    st.info("No tickets match the selected filters.")
else:
    table_rows = []
    for ticket in tickets:
        try:
            created = datetime.fromisoformat(ticket["created_at"]).astimezone().strftime("%Y-%m-%d %H:%M")
        except (ValueError, TypeError):
            created = ticket["created_at"]
        table_rows.append({
            "ID": ticket["id"],
            "Title": ticket["title"],
            "Priority": ticket["priority"],
            "Status": ticket["status"],
            "Created": created,
        })
    st.dataframe(table_rows, use_container_width=True, hide_index=True)

    st.markdown("#### Update or delete a ticket")
    for ticket in tickets:
        with st.container(border=True):
            left, middle, right = st.columns([3, 2, 1])
            with left:
                st.markdown(f"**#{ticket['id']} — {ticket['title']}**")
                if ticket["description"]:
                    st.caption(ticket["description"])
                st.caption(f"Priority: {ticket['priority']} · Current status: {ticket['status']}")
            with middle:
                new_status = st.selectbox(
                    "Change status",
                    STATUSES,
                    index=STATUSES.index(ticket["status"]),
                    key=f"status_{ticket['id']}",
                )
                new_priority = st.selectbox(
                    "Change priority",
                    PRIORITIES,
                    index=PRIORITIES.index(ticket["priority"]),
                    key=f"priority_{ticket['id']}",
                )
                if st.button("Save changes", key=f"save_{ticket['id']}", use_container_width=True):
                    try:
                        update_response = httpx.patch(
                            f"{API_URL}/tickets/{ticket['id']}",
                            json={"status": new_status, "priority": new_priority},
                            timeout=8.0,
                        )
                        if update_response.status_code == 200:
                            st.success(f"Ticket #{ticket['id']} updated.")
                            st.rerun()
                        else:
                            st.error(f"Update failed: {update_response.text}")
                    except httpx.HTTPError as exc:
                        st.error(f"API request failed: {exc}")
            with right:
                st.write("")
                st.write("")
                if st.button("Delete", key=f"delete_{ticket['id']}", type="secondary", use_container_width=True):
                    try:
                        delete_response = httpx.delete(f"{API_URL}/tickets/{ticket['id']}", timeout=8.0)
                        if delete_response.status_code == 204:
                            st.success(f"Ticket #{ticket['id']} deleted.")
                            st.rerun()
                        else:
                            st.error(f"Delete failed: {delete_response.text}")
                    except httpx.HTTPError as exc:
                        st.error(f"API request failed: {exc}")
