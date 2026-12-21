# Protokol Fresh-Critic Review (Edisi Pro)

Diadaptasi dari `anidoodle` (`review.md`) dan `Sarabakawa Quality Guard`. Gunakan pada proyek berdurasi > 30 detik atau mode `anidoodle-32`, `lemo-99`, `documentary-noir`, dan semua mode 3D.

1. **Pemisah Pembuat & Reviewer:** setelah storyboard, still kunci, dan render penuh, panggil **subagent baru / prompt bersih** (yang tidak melihat proses coding sebelumnya) untuk mengkritisi output.
2. **Format Verdict:**
   - Status: `KEEP` | `REFINE_LOOK` | `REFINE_TIMING` | `FIX_BUG` | `BLOCKED`
   - Daftar masalah terurut dari paling besar lengkap dengan timestamp/frame & lokasi layar.
3. **Batas Iterasi:** maksimal **3 ronde perbaikan**, dicatat di `ledger.md` proyek. Jika masih ada masalah setelah ronde ke-3, laporkan jujur ke user dan minta keputusan.
4. **Kepatuhan Lintas LLM:**
   - **Claude Pro / Gemini Pro (Antigravity):** boleh pakai subagent terpisah secara paralel.
   - **GPT / DeepSeek / Single-call API:** jalankan 1 panggilan API terpisah dengan *system prompt critic* tanpa menyertakan histori build panjang.
