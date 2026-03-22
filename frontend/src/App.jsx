import React, { useEffect, useState } from "react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:5001";

const initialForm = {
  title: "",
  description: "",
};

function formatDate(value) {
  if (!value) {
    return "Just now";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

export default function App() {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [completingId, setCompletingId] = useState(null);
  const [deletingId, setDeletingId] = useState(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function loadItems() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE_URL}/items`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Failed to fetch items.");
      }

      setItems(data.items || []);
    } catch (err) {
      setError(err.message || "Failed to fetch items.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadItems();
  }, []);

  function handleChange(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API_BASE_URL}/items`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(form),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Failed to create item.");
      }

      setItems((current) => [data.item, ...current]);
      setForm(initialForm);
      setSuccess("Todo created successfully.");
    } catch (err) {
      setError(err.message || "Failed to create item.");
    } finally {
      setSaving(false);
    }
  }

  async function handleComplete(itemId) {
    setCompletingId(itemId);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API_BASE_URL}/items/${itemId}/complete`, {
        method: "PATCH",
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Failed to mark item as completed.");
      }

      setItems((current) =>
        current.map((item) => (item.id === itemId ? data.item : item)),
      );
      setSuccess("Todo marked as completed.");
    } catch (err) {
      setError(err.message || "Failed to mark item as completed.");
    } finally {
      setCompletingId(null);
    }
  }

  async function handleDelete(itemId) {
    setDeletingId(itemId);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API_BASE_URL}/items/${itemId}`, {
        method: "DELETE",
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Failed to delete item.");
      }

      setItems((current) => current.filter((item) => item.id !== itemId));
      setSuccess("Todo deleted successfully.");
    } catch (err) {
      setError(err.message || "Failed to delete item.");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <main className="app-shell">
      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow">Todo App</p>
          <h1>Todos</h1>
          <p className="hero-text"></p>
        </div>
      </section>

      <section className="content-grid">
        <article className="panel form-panel">
          <h2>Add a New Todo</h2>
          <form onSubmit={handleSubmit} className="todo-form">
            <label>
              Title
              <input
                name="title"
                type="text"
                value={form.title}
                onChange={handleChange}
                placeholder="Finish deployment notes"
                maxLength={120}
                required
              />
            </label>

            <label>
              Description
              <textarea
                name="description"
                value={form.description}
                onChange={handleChange}
                placeholder="Add a short description for this task."
                rows="5"
              />
            </label>

            <button type="submit" disabled={saving}>
              {saving ? "Saving..." : "Create Todo"}
            </button>
          </form>

          {success ? <p className="message success">{success}</p> : null}
          {error ? <p className="message error">{error}</p> : null}
        </article>

        <article className="panel list-panel">
          <div className="panel-header">
            <h2>Existing Items</h2>
            <button type="button" className="secondary" onClick={loadItems}>
              Refresh
            </button>
          </div>

          {loading ? <p className="empty-state">Loading items...</p> : null}

          {!loading && items.length === 0 ? (
            <p className="empty-state">
              No todos yet. Add one from the form to get started.
            </p>
          ) : null}

          <div className="todo-list">
            {items.map((item) => (
              <article
                key={item.id}
                className={`todo-card ${item.completed ? "completed" : ""}`}
              >
                <div className="todo-meta">
                  <span className="todo-id">#{item.id}</span>
                  <span>{formatDate(item.created_at)}</span>
                </div>
                <h3>{item.title}</h3>
                <p>{item.description || "No description provided."}</p>
                <div className="card-actions">
                  <button
                    type="button"
                    className="secondary complete-btn"
                    disabled={
                      item.completed ||
                      completingId === item.id ||
                      deletingId === item.id
                    }
                    onClick={() => handleComplete(item.id)}
                  >
                    {item.completed
                      ? "Completed"
                      : completingId === item.id
                        ? "Completing..."
                        : "Mark Completed"}
                  </button>
                  <button
                    type="button"
                    className="danger-btn"
                    disabled={
                      deletingId === item.id || completingId === item.id
                    }
                    onClick={() => handleDelete(item.id)}
                  >
                    {deletingId === item.id ? "Deleting..." : "Delete"}
                  </button>
                </div>
              </article>
            ))}
          </div>
        </article>
      </section>
    </main>
  );
}
