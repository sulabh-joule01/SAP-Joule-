# Material Creation Approval Checklist

## Mandatory Information Before Submission

### Business Context (All Material Types)
- [ ] Business objective documented
- [ ] Affected business process identified
- [ ] Responsible data owner confirmed
- [ ] Countries and plants specified
- [ ] Source of truth document referenced
- [ ] Duplicate check performed and result documented

### Mandatory Fields — FERT (Finished Product)
- [ ] Short description (all required languages: EN + local country languages)
- [ ] Material group
- [ ] Base unit of measure
- [ ] Gross weight + net weight + weight unit
- [ ] Product hierarchy
- [ ] Classification class + all mandatory characteristics
- [ ] Valuation class (must be FERT-compatible)
- [ ] Price control = S (standard price)
- [ ] Standard price > 0
- [ ] MRP type
- [ ] In-house production time
- [ ] Sales data: sales org + distribution channel + delivering plant

### Mandatory Fields — ROH (Raw Material)
- [ ] Short description
- [ ] Material group
- [ ] Base unit of measure
- [ ] Gross weight + net weight + weight unit
- [ ] Valuation class (must be ROH-compatible)
- [ ] Price control (S or V)
- [ ] MRP type + planned delivery time
- [ ] Purchasing group
- [ ] Purchasing organisation assignment

### Mandatory Fields — HALB (Semi-Finished)
- [ ] Short description
- [ ] Material group
- [ ] Base unit of measure
- [ ] Gross weight + net weight + weight unit
- [ ] Valuation class
- [ ] Price control = S
- [ ] MRP type
- [ ] In-house production time OR planned delivery time (depending on sourcing)

### Mandatory Fields — HAWA (Trading Goods)
- [ ] Short description
- [ ] Material group
- [ ] Base unit of measure
- [ ] Gross weight + net weight + weight unit
- [ ] Product hierarchy
- [ ] Valuation class
- [ ] Price control (S or V)
- [ ] MRP type + planned delivery time
- [ ] Sales data: sales org + distribution channel + delivering plant
- [ ] Purchasing group

### Mandatory Fields — DIEN (Service)
- [ ] Short description
- [ ] Material group
- [ ] Base unit of measure = AU (Activity Unit) or HR (Hours)
- [ ] No weight/dimension required
- [ ] Purchasing group (if externally procured)

### Mandatory Fields — VERP (Packaging Material)
- [ ] Short description
- [ ] Material group
- [ ] Base unit of measure
- [ ] Gross weight + net weight + weight unit
- [ ] Valuation class
- [ ] MRP type

## Country-Specific Mandatory Fields

### Finland (FI)
- [ ] Finnish language description (language FI)
- [ ] Customs tariff number (if imported)
- [ ] Weight in KG

### Sweden (SE)
- [ ] Swedish language description (language SV)
- [ ] Customs tariff number (if imported)
- [ ] Weight in KG

### Germany (DE)
- [ ] German language description (language DE)
- [ ] Weight in KG (DIN standard)
- [ ] Dimensions in MM or M (DIN standard)

### France (FR)
- [ ] French language description (language FR)
- [ ] Legal denomination (food/pharma materials)
- [ ] Weight in KG

## Approval Gate Checklist

Before presenting to approver, confirm:
- [ ] All mandatory fields populated
- [ ] No validation errors (CONFIRMED_ERROR findings)
- [ ] Duplicate check performed — no unresolved HIGH-confidence duplicates
- [ ] Country-specific requirements met for all requested countries
- [ ] Business rules validation passed
- [ ] Data owner identified
- [ ] Business justification documented
