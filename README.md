# School Journal Bot

Telegram bot for managing school grades.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure environment:
   - Rename `.env.example` to `.env`
   - Set `BOT_TOKEN` and `SUPER_ADMIN_ID`

3. Run the bot:
   ```bash
   python bot.py
   ```

## Roles & Features

- **Super Admin**: Create schools, add school admins.
- **School Admin**: Manage classes, subjects, teachers, students. Assign teachers. Broadcast.
- **Teacher**: View classes, grade students, export journal (Excel).
- **Student**: View own grades.

## Usage

- Start with `/start`.
- If you are Super Admin, use `/admin` to open dashboard.
- If you are School Admin, use `/school_admin`.
- If you are Teacher, use `/teacher`.
- If you are Student, use `/student`.
