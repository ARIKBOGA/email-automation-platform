# Email Automation Platform - API Endpoints Documentation

## Overview

This document describes all available API endpoints in the Email Automation Platform. The platform uses RESTful conventions with JSON request/response bodies.

**Base URL:** `/api/v1`

All endpoints require a `tenant_id` query parameter (or in request body for POST) to ensure proper multi-tenant isolation.

---

## Contact Management Endpoints

### Create Contact
- **Endpoint:** `POST /contacts`
- **Status Code:** 201 Created
- **Request Body:**
  ```json
  {
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "company_name": "Acme Corp",
    "job_title": "CTO",
    "country_code": "DE",
    "timezone": "Europe/Berlin",
    "industry": "Technology",
    "interests": ["email", "marketing"],
    "consent_given": true,
    "tenant_id": "uuid"
  }
  ```
- **Response:**
  ```json
  {
    "id": "uuid",
    "tenant_id": "uuid",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "status": "active",
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
  ```
- **Error Codes:**
  - `400`: Duplicate email or validation error
  - `500`: Server error

### Get Contact
- **Endpoint:** `GET /contacts/{contact_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Response:** Contact object
- **Error Codes:**
  - `404`: Contact not found
  - `500`: Server error

### List Contacts
- **Endpoint:** `GET /contacts`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
  - `status` (optional): Filter by status (active, unsubscribed, bounced, etc.)
  - `industry` (optional): Filter by industry
  - `country_code` (optional): Filter by country code
  - `search` (optional): Search by name or email
  - `page` (optional, default=1): Page number (≥1)
  - `page_size` (optional, default=20): Items per page (1-100)
- **Response:**
  ```json
  {
    "total": 150,
    "page": 1,
    "page_size": 20,
    "items": [
      {
        "id": "uuid",
        "email": "contact@example.com",
        ...
      }
    ]
  }
  ```

### Update Contact
- **Endpoint:** `PUT /contacts/{contact_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Request Body:** Any contact fields (partial update)
  ```json
  {
    "first_name": "Jane",
    "job_title": "VP Engineering",
    "industry": "Finance"
  }
  ```
- **Response:** Updated contact object
- **Error Codes:**
  - `404`: Contact not found
  - `400`: Validation error (e.g., duplicate email)
  - `500`: Server error

### Delete Contact
- **Endpoint:** `DELETE /contacts/{contact_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
  - `soft` (optional, default=true): Soft delete (mark as deleted) or hard delete
- **Status Code:** 204 No Content
- **Error Codes:**
  - `404`: Contact not found
  - `500`: Server error

---

## Campaign Management Endpoints

### Create Campaign
- **Endpoint:** `POST /campaigns`
- **Request Body:**
  ```json
  {
    "name": "Q1 Marketing Campaign",
    "campaign_type": "marketing",
    "from_name": "John Doe",
    "from_email": "campaigns@example.com",
    "reply_to": "support@example.com",
    "template_id": "uuid",
    "segment_ids": ["uuid1", "uuid2"],
    "excluded_segment_ids": [],
    "tenant_id": "uuid"
  }
  ```
- **Status Code:** 201 Created
- **Response:** Campaign object
- **Error Codes:**
  - `400`: Validation error
  - `500`: Server error

### Get Campaign
- **Endpoint:** `GET /campaigns/{campaign_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Response:** Campaign object
- **Error Codes:**
  - `404`: Campaign not found
  - `500`: Server error

### List Campaigns
- **Endpoint:** `GET /campaigns`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
  - `status` (optional): Filter by status (draft, scheduled, sending, completed, etc.)
  - `page` (optional, default=1): Page number
  - `page_size` (optional, default=20): Items per page (1-100)
- **Response:** Campaign list with pagination
- **Error Codes:**
  - `500`: Server error

### Update Campaign
- **Endpoint:** `PUT /campaigns/{campaign_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Request Body:** Campaign fields to update
  ```json
  {
    "name": "Updated Campaign Name",
    "from_name": "Jane Doe",
    "segment_ids": ["uuid1"],
    "scheduled_at": "2024-02-01T10:00:00Z"
  }
  ```
- **Response:** Updated campaign object
- **Error Codes:**
  - `404`: Campaign not found
  - `400`: Validation error
  - `500`: Server error

### Delete Campaign
- **Endpoint:** `DELETE /campaigns/{campaign_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Status Code:** 204 No Content (soft delete)
- **Error Codes:**
  - `404`: Campaign not found
  - `500`: Server error

---

## Email Template Endpoints

### Create Email Template
- **Endpoint:** `POST /campaigns/templates`
- **Request Body:**
  ```json
  {
    "name": "Welcome Email",
    "description": "Welcome email for new subscribers",
    "subject": "Welcome to our platform",
    "preheader": "Get started today",
    "html_body": "<html><body>Welcome {{first_name}}!</body></html>",
    "text_body": "Welcome!",
    "available_translations": ["en", "de"],
    "tenant_id": "uuid"
  }
  ```
- **Status Code:** 201 Created
- **Response:** Email template object with version info
- **Error Codes:**
  - `400`: Validation error
  - `500`: Server error

### Get Email Template
- **Endpoint:** `GET /campaigns/templates/{template_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Response:** Email template object
- **Error Codes:**
  - `404`: Template not found
  - `500`: Server error

### List Email Templates
- **Endpoint:** `GET /campaigns/templates`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
  - `page` (optional, default=1): Page number
  - `page_size` (optional, default=20): Items per page
- **Response:** List of email templates
- **Error Codes:**
  - `500`: Server error

### Update Email Template
- **Endpoint:** `PUT /campaigns/templates/{template_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Request Body:** Template fields to update
  ```json
  {
    "subject": "Updated Subject",
    "html_body": "<html><body>Updated content</body></html>"
  }
  ```
- **Response:** Updated template object (version incremented)
- **Error Codes:**
  - `404`: Template not found
  - `400`: Validation error
  - `500`: Server error

---

## Segment Management Endpoints

### Create Segment
- **Endpoint:** `POST /campaigns/segments`
- **Request Body:**
  ```json
  {
    "name": "VIP Customers",
    "description": "Our best customers",
    "segment_type": "static",
    "rules": null,
    "tenant_id": "uuid"
  }
  ```
- **Status Code:** 201 Created
- **Response:** Segment object
- **Error Codes:**
  - `400`: Validation error
  - `500`: Server error

### Get Segment
- **Endpoint:** `GET /campaigns/segments/{segment_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Response:** Segment object
- **Error Codes:**
  - `404`: Segment not found
  - `500`: Server error

### List Segments
- **Endpoint:** `GET /campaigns/segments`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
  - `page` (optional, default=1): Page number
  - `page_size` (optional, default=20): Items per page
- **Response:** Segment list with pagination
- **Error Codes:**
  - `500`: Server error

### Update Segment
- **Endpoint:** `PUT /campaigns/segments/{segment_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Request Body:** Segment fields to update
  ```json
  {
    "name": "Premium VIP",
    "rules": {
      "revenue": {
        "operator": "gte",
        "value": 10000
      }
    }
  }
  ```
- **Response:** Updated segment object
- **Error Codes:**
  - `404`: Segment not found
  - `400`: Validation error
  - `500`: Server error

---

## Email Sending Logs Endpoints

### Create Email Send Log
- **Endpoint:** `POST /email-logs`
- **Request Body:**
  ```json
  {
    "tenant_id": "uuid",
    "contact_id": "uuid",
    "campaign_id": "uuid",
    "idempotency_key": "unique-key-for-idempotency",
    "esp_provider": "sendgrid",
    "recipient_email": "john@example.com"
  }
  ```
- **Status Code:** 201 Created
- **Response:** Email send log object
- **Error Codes:**
  - `400`: Validation error
  - `500`: Server error

### Get Email Send Log
- **Endpoint:** `GET /email-logs/{log_id}`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Response:** Email send log object with delivery tracking
- **Error Codes:**
  - `404`: Log not found
  - `500`: Server error

### List Email Send Logs
- **Endpoint:** `GET /email-logs`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
  - `campaign_id` (optional): Filter by campaign
  - `contact_id` (optional): Filter by contact
  - `status` (optional): Filter by delivery status
  - `page` (optional, default=1): Page number
  - `page_size` (optional, default=20): Items per page
- **Response:** Email log list with pagination
- **Error Codes:**
  - `500`: Server error

### Update Email Delivery Status
- **Endpoint:** `PATCH /email-logs/{log_id}/status`
- **Query Parameters:**
  - `tenant_id` (required): UUID of tenant
- **Request Body:**
  ```json
  {
    "status": "delivered",
    "timestamp": "2024-01-15T10:35:00Z"
  }
  ```
- **Response:** Updated email send log
- **Supported Statuses:**
  - `queued`: Email queued for sending
  - `sent`: Email sent to ESP
  - `delivered`: Email delivered to recipient
  - `opened`: Email opened by recipient
  - `clicked`: Link clicked in email
  - `bounced_soft`: Temporary delivery failure
  - `bounced_hard`: Permanent delivery failure
  - `complained`: Spam complaint received
  - `unsubscribed`: Recipient unsubscribed
  - `failed`: Delivery failed
- **Error Codes:**
  - `404`: Log not found
  - `400`: Invalid status
  - `500`: Server error

---

## Error Handling

All error responses follow this format:
```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes
- `200`: Success
- `201`: Resource created
- `204`: Success with no content
- `400`: Bad request (validation error)
- `404`: Resource not found
- `500`: Internal server error

---

## Authentication & Authorization

Currently, endpoints are protected by tenant_id isolation. Each request must include the correct tenant_id to access resources belonging to that tenant.

**Future Enhancement:** JWT token-based authentication will be implemented.

---

## Rate Limiting

Rate limiting will be implemented based on tenant subscription tier.

**Future Enhancement:** Rate limit headers will be included in responses.

---

## Pagination

List endpoints support pagination:
- `page`: 1-based page number (default: 1)
- `page_size`: Items per page (default: 20, max: 100)
- Response includes: `total` (total items), `page`, `page_size`, `items`

---

## Examples

### Create Contact and Campaign Flow

```bash
# 1. Create contact
curl -X POST http://localhost:8000/api/v1/contacts \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "first_name": "John",
    "tenant_id": "550e8400-e29b-41d4-a716-446655440000"
  }'

# 2. Create email template
curl -X POST http://localhost:8000/api/v1/campaigns/templates \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Welcome Email",
    "subject": "Welcome!",
    "html_body": "<html><body>Welcome {{first_name}}!</body></html>",
    "text_body": "Welcome!",
    "tenant_id": "550e8400-e29b-41d4-a716-446655440000"
  }'

# 3. Create segment
curl -X POST http://localhost:8000/api/v1/campaigns/segments \
  -H "Content-Type: application/json" \
  -d '{
    "name": "All Contacts",
    "segment_type": "static",
    "tenant_id": "550e8400-e29b-41d4-a716-446655440000"
  }'

# 4. Create campaign
curl -X POST http://localhost:8000/api/v1/campaigns \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Welcome Campaign",
    "from_name": "John",
    "from_email": "campaigns@example.com",
    "template_id": "<template_id_from_step_2>",
    "segment_ids": ["<segment_id_from_step_3>"],
    "tenant_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

---

## API Versioning

Current API version: `v1` (in URL path `/api/v1`)

---

## Contact & Support

For API documentation and support, see the main [README.md](../README.md) file.
