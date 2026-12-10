
# Frontend

## 1. Overview

The frontend provides a web interface for users to manage Markdown notes.

## 2. Planned Technology

- HTML5
- CSS3
- JavaScript
- Fetch API

## 3. Main Features

- Create notes.
- View notes.
- Edit notes.
- Delete notes.
- Upload attachments.
- Search notes.
- Display ranked search results.

## 4. Planned Structure

```text
frontend/
│
├── index.html
├── css/
│   └── style.css
│
├── js/
│   └── app.js
│
└── README.md
```

## 5. API Integration

The frontend communicates with the backend through Amazon API Gateway.

Example:

```javascript
fetch(`${API_BASE_URL}/notes`)
  .then(response => response.json())
  .then(data => {
    console.log(data);
  });
```

API_BASE_URL will be configured after API Gateway deployment.

## 6. Development Status

Frontend implementation is planned for Week 2.
