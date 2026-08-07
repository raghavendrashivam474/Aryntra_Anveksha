# AI Health Screening System Manifest

**Version:** v0.1.0
**Status:** Draft
**Purpose:** Engineering Foundation

---

# Vision

AI Health Screening System is a reusable engineering foundation for building AI-powered backend systems.

It is **not** a product.

It is **not** a template generated from a single project.

It is a curated collection of reusable engineering capabilities extracted from production-ready projects under the Aryntra ecosystem.

The objective is to eliminate repeated engineering effort while preserving clean architecture and domain independence.

---

# Philosophy

A capability belongs in AI Health Screening System only if it is independent of any specific business domain.

Every included component should be reusable across multiple domains such as:

- Healthcare
- Education
- Finance
- Legal
- Productivity
- Government
- Research

If replacing domain terminology requires little or no modification, the capability belongs here.

Otherwise, it remains inside the original product.

---

# Core Principles

## Infrastructure over Business Logic

Starter contains engineering infrastructure.

Starter does not contain product logic.

---

## Domain Agnostic

Every component should work regardless of industry.

---

## Clean Architecture

Components should have clearly separated responsibilities.

Business logic must never leak into infrastructure.

---

## Extensibility

Every capability should be replaceable or extendable without changing unrelated modules.

---

## Minimal Assumptions

Starter should assume as little as possible about:

- database schema
- AI provider
- frontend
- deployment
- business workflows

---

# Included Capabilities

The following capabilities are intended to become part of AI Health Screening System.

## Backend

- Decision Engine
- AI Provider Interface
- Rule Engine Framework
- API Foundation
- Database Connection Layer
- Configuration
- Logging
- Exception Handling

---

## Testing

- Testing Framework
- Decision Engine Test Templates
- Shared Testing Utilities

---

## Documentation

- Architecture Templates
- Engineering Log Template
- Sprint Report Template
- Planning Structure
- ADR (Architecture Decision Record) Templates

---

## Repository

- Standard Folder Structure
- Git Ignore
- README Template
- Licensing Template

---

# Explicitly Excluded

The following never belong inside Starter.

## Business Logic

- Medicine Rules
- Career Rules
- Legal Rules
- Financial Rules

---

## Domain Models

- Medicines
- Doctors
- Students
- Courses
- Pharmacies

---

## APIs

- Medicine APIs
- Store APIs
- Product-specific Endpoints

---

## Data

- Seed Data
- Production Datasets
- Customer Data

---

## Documentation

- Product Sprint Reports
- Product Roadmaps
- Product Requirements

---

# Extraction Rule

Before copying any file into Starter, answer one question.

> Would this file still make sense if every mention of the current domain were replaced with another domain?

If the answer is **YES**, the file is a candidate for Starter.

If the answer is **NO**, the file remains inside the originating product.

---

# Capability Extraction Workflow

Every extraction follows the same process.

1. Inspect the capability.
2. Identify domain dependencies.
3. Separate infrastructure from business logic.
4. Copy only reusable infrastructure.
5. Replace domain-specific implementations with extension points.
6. Verify the capability remains domain agnostic.

---

# Current Extraction Status

| Capability | Status |
|------------|--------|
| Decision Engine | ✅ Approved |
| API Foundation | ✅ Approved |
| Database Foundation | ✅ Approved |
| Testing Foundation | ✅ Approved |
| Documentation Framework | ✅ Approved |

---

# Long-Term Goal

AI Health Screening System should become the engineering foundation for future Aryntra products, enabling new repositories to begin with a proven, reusable architecture while allowing each product to implement its own domain-specific capabilities independently.
