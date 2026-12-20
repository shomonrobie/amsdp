# AMSDP Visual Asset Inventory, Hardware Store & Product Images Record (V1.1)

**Document ID:** `AMSDP-RPT-VISUAL-ASSETS-HARDWARE-V1.1`  
**Base Directory:** `E:\amsdp\docs\dsh_win`  
**Date:** 2026-12-19 (`Asia/Dhaka`)  
**Status:** **AUTHORITATIVE INVENTORY & COMPLIANCE RECORD**  
**Design Standard:** Impeccable v4.13.16  
**Author:** DeepSeek Harness (DSH) Lead Agent  

---

## 1. Visual Hierarchy & Brand Independence Principle

In accordance with product owner instructions:
1. **Brand Independence:** All third-party supplier brand references (including Star Tech) and reference citation banners have been completely removed from public pages, content dictionaries, and metadata.
2. **Pricing Transparency:** Prices are presented against a standard **"Regular Market Price"** (*"নিয়মিত বাজারদর"*) benchmark with the calculated **3% facility savings** (*"৩% সাশ্রয়"*) and indicative quotation disclaimers.
3. **Primary Product Evidence:** Actual, authenticated AMSDP application screenshots serve as the primary visual proof of product capability.
4. **Real Hardware Photography:** Each product in the Hardware Store displays an authentic, isolated hardware product image stored locally in `frontend/public/images/hardware/` to provide an authentic shopping experience.
5. **No Commercial Checkout:** The Hardware Store functions strictly as a facility visual-commerce and quotation demonstration. Zero live customer payments or orders are accepted.

---

## 2. Product Screenshot Asset Inventory

All application screenshots were captured from live, authenticated test runs (`var/odrw032/evidence/shots/`) and deployed to `frontend/public/images/product/`:

| Asset File | Native Resolution | File Size | UI Context & Verifiable Details | Usage on Website |
|---|---|---:|---|---|
| `01_org_wide_dashboard.png` | 1440 × 1402 px | 188 KB | Organization-wide multi-branch dashboard, 6 branches, real-time KPI metrics (`Booked`, `Checked-in`, `Waiting`, `Completed`, `Cancelled`, `No-show`), today's queue table, and upcoming branch volume. | **Homepage Hero Window, Scrollytelling Step 5, and About Page** |
| `02_branch_specific_dashboard.png` | 1440 × 1200 px | 176 KB | Single branch daily operational board with active appointment booking, calendar slots, and check-in actions. | **Scrollytelling Step 1 & Features Page** |
| `06_doctor_unchanged.png` | 1440 × 1200 px | 96 KB | Doctor dedicated consultation worklist (Dr. Kamal Hossain, Chamber 201), patient queue sequence, and multi-branch session switcher. | **Scrollytelling Step 4 & Solutions Page** |
| `08_assistant.png` | 1440 × 1200 px | 96 KB | Assistant dedicated workspace showing role-filtered navigation, doctor chamber queue, next-patient call controls, and missed-turn recovery interface. | **Scrollytelling Step 3 & Solutions Page** |
| `09_branch_overview.png` | 1440 × 1200 px | 97 KB | Multi-branch operational matrix comparing live patient flow across Chattogram, Dhanmondi, Gulshan, Main, and Uttara branches. | **Solutions Page (Hospital & Polyclinic Groups)** |

---

## 3. AMSDP Hardware Store: Product Catalogue & Images (15 Models)

All product images are stored locally in `frontend/public/images/hardware/` and served directly by Next.js:

| Category | Brand & Model | Regular Market Price | AMSDP Facility Rate | Clinic Savings | Local Image Asset | AMSDP Workflow Role |
|---|---|---:|---:|---:|---|---|
| **Thermal Printer** | Xprinter XP-58IIH USB 58mm Thermal Receipt Printer | ৳3,200 | **৳3,104** | ৳96 (3% off) | `/images/hardware/xp-58iih.jpg` | Verified for AMSDP Token Slips (58mm) |
| **Thermal Printer** | Xprinter XP-N160II 80mm USB+LAN Auto-Cutter | ৳6,500 | **৳6,305** | ৳195 (3% off) | `/images/hardware/xp-n160ii.jpg` | High-Volume Reception & Auto-Cutter (80mm) |
| **Thermal Printer** | Rongta RP326 80mm Triple Interface POS Printer | ৳7,800 | **৳7,566** | ৳234 (3% off) | `/images/hardware/rongta-rp326.jpg` | Heavy-Duty Polyclinic Counter Printing |
| **Paper Roll** | AMSDP Supply 58mm × 40mm Thermal Roll (Pack of 10) | ৳480 | **৳466** | ৳14 (3% off) | `/images/hardware/paper-58mm.jpg` | Standard 58mm Token Receipt Paper (~2,000 slips) |
| **Paper Roll** | AMSDP Supply 80mm × 70mm High-Grade Roll (Pack of 10) | ৳1,100 | **৳1,067** | ৳33 (3% off) | `/images/hardware/paper-80mm.jpg` | Extended 80mm High-Capacity Paper Roll (~6,500 slips) |
| **Waiting Display** | Walton 32" HD Smart Google TV (Wi-Fi + Browser) | ৳18,500 | **৳17,945** | ৳555 (3% off) | `/images/hardware/tv-walton-32.jpg` | Verified for AMSDP Waiting-Room DQDS |
| **Waiting Display** | Xiaomi 43" 4K UHD Smart Google TV (Frameless) | ৳34,000 | **৳32,980** | ৳1,020 (3% off) | `/images/hardware/tv-xiaomi-43.jpg` | Hospital Lobby & Multi-Chamber Display |
| **Monitor** | ViewSonic VA2215-H 21.5" Full HD Low-Blue-Light | ৳11,500 | **৳11,155** | ৳345 (3% off) | `/images/hardware/mon-viewsonic-22.jpg` | Reception Counter & Doctor Chamber Display |
| **Mini PC** | Beelink EQ12 Mini PC (Intel N100 / 8GB / 256GB NVMe) | ৳22,500 | **৳21,825** | ৳675 (3% off) | `/images/hardware/minipc-intel-n100.jpg` | Mounts Behind DQDS Waiting-Hall TVs |
| **Desktop PC** | HP Pro Tower 280 G9 Core i3 12th Gen Business PC | ৳46,000 | **৳44,620** | ৳1,380 (3% off) | `/images/hardware/pc-hp-pro.jpg` | Continuous 24/7 Reception Desk Workstation |
| **Laptop** | Lenovo V15 G4 Core i3 12th Gen 15.6" Full HD Laptop | ৳49,500 | **৳48,015** | ৳1,485 (3% off) | `/images/hardware/lap-lenovo-v15.jpg` | Clinic Administrator & Doctor Chamber Laptop |
| **Networking** | TP-Link Archer C6 AC1200 Gigabit Dual-Band Router | ৳3,250 | **৳3,153** | ৳97 (3% off) | `/images/hardware/net-tplink-c6.jpg` | Clinic Local Network Backbone & TV Streamer |
| **Networking** | D-Link DGS-1008A 8-Port Gigabit Network Switch | ৳1,850 | **৳1,795** | ৳55 (3% off) | `/images/hardware/net-dlink-8port.jpg` | Wired LAN Expansion for Multi-Chamber Clinics |
| **Power / UPS** | Prolink PRO701SFC 650VA Line Interactive Offline UPS | ৳3,600 | **৳3,492** | ৳108 (3% off) | `/images/hardware/ups-prolink-650va.jpg` | Load-Shedding Power Backup for Token Printer & PC |
| **Scanner** | Netum NT-1228BL 1D/2D QR Barcode Scanner with Stand | ৳4,200 | **৳4,074** | ৳126 (3% off) | `/images/hardware/acc-scanner-2d.jpg` | Hands-Free 1-Second Patient Arrival Check-In |

---

## 4. Live Verification Screenshots

Rendered on the running Ubuntu deployment host (`http://192.168.68.108:3100/`) and preserved in `E:\amsdp\docs\dsh_win\evidence\`:

1. [deployed_store_with_images_bn.png](<E:\amsdp\docs\dsh_win\evidence\deployed_store_with_images_bn.png>) — Live Hardware Store in Bangla displaying real product images, 3% savings chips, and no third-party branding.
2. [deployed_store_with_images_en.png](<E:\amsdp\docs\dsh_win\evidence\deployed_store_with_images_en.png>) — Live Hardware Store in English with product images, specs dialog triggers, and quotation drawer.
3. [deployed_scrolly_desktop.png](<E:\amsdp\docs\dsh_win\evidence\deployed_scrolly_desktop.png>) — Live Homepage sticky 5-step clinic journey (*"One appointment. A smoother clinic journey."*).
