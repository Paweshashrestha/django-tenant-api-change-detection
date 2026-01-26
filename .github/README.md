# GitHub Actions Workflows

This directory contains GitHub Actions workflows for automated CI/CD and notifications.

## Workflows

### 1. `telegram-notifications.yml`
Sends Telegram notifications for:
- **Push events** to main/master/develop branches
- **Pull Request events**: opened, closed, updated, reopened

### 2. `ci.yml`
Runs automated tests and sends results to Telegram:
- Linting with Ruff
- Running pytest test suite
- Sending test results notification

## Setup

### 1. Create a Telegram Bot

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Save the **bot token** (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Get Your Chat ID

1. Start a chat with your bot
2. Send any message to your bot
3. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
4. Look for `"chat":{"id":123456789}` in the response
5. Save the **chat ID** (the number)

### 3. Add GitHub Secrets

1. Go to your GitHub repository
2. Navigate to **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Add these secrets:
   - `TELEGRAM_BOT_TOKEN`: Your bot token from step 1
   - `TELEGRAM_CHAT_ID`: Your chat ID from step 2

### 4. Configure Workflow Branches

Edit `.github/workflows/telegram-notifications.yml` and update the branches in the `on.push.branches` section to match your repository's branch names.

## Notification Examples

### Push Notification
```
🚀 New Push to Repository

📦 Repository: `username/repo-name`
🌿 Branch: `main`
👤 Author: John Doe
📝 Commit: `abc1234`

💬 Message:
```
Fixed bug in API change detection
```

🔗 [View Commit](https://github.com/...)
🔗 [View Changes](https://github.com/...)
```

### Pull Request Opened
```
🔀 New Pull Request Opened

📦 Repository: `username/repo-name`
🌿 From: `feature-branch` → `main`
👤 Author: @johndoe

📝 Title:
```
Add new API endpoint for users
```

🔗 [View Pull Request](https://github.com/...)
```

### Pull Request Merged
```
🎉 Pull Request ✅ Merged

📦 Repository: `username/repo-name`
👤 Author: @johndoe

📝 Title:
```
Add new API endpoint for users
```

🔗 [View Pull Request](https://github.com/...)
```
![image alt]([image_url](https://github.com/Paweshashrestha/django-tenant-api-change-detection/blob/e9c728cfe1ce07640ec43eec4c675b81f0d70834/Screenshot%20From%202026-01-26%2009-51-29.png))
## Customization

You can customize the notification messages by editing the workflow files:
- Change emoji or formatting
- Add more information
- Modify which events trigger notifications
- Add additional notification channels

## Troubleshooting

### Notifications not working?

1. **Check secrets are set**: Go to Settings → Secrets and verify both `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are present
2. **Verify bot token**: Test your bot token by visiting: `https://api.telegram.org/bot<TOKEN>/getMe`
3. **Check chat ID**: Make sure you've sent at least one message to your bot
4. **Check workflow logs**: Go to Actions tab and check the workflow run logs for errors

### Test your bot manually

```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/sendMessage" \
  -d "chat_id=<YOUR_CHAT_ID>" \
  -d "text=Test message"
```

