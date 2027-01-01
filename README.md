<p align="center">
  <img src="docs/images/ample-icon.png" width="112" height="112" alt="Ample icon">
</p>

<h1 align="center">Ample</h1>

<p align="center">
  A calm, private budget and goal tracker for Android.<br>
  No account, no ads, no tracking. Your data stays on your phone.
</p>

<p align="center">
  <a href="docs/android-fork.md"><b>Android fork release guide</b></a>
</p>

https://github.com/user-attachments/assets/84aece29-3b54-4bf6-943b-992db888f384

<p align="center">
  <img src="docs/images/screens/home.png" width="31%" alt="Home, showing what is left at month end, a bar of where the money goes, and fixed costs">
  <img src="docs/images/screens/add-spend.png" width="31%" alt="Adding ₹480 to Eating out, with Other and More categories in view">
  <img src="docs/images/screens/activity.png" width="31%" alt="Activity, listing spends and loan repayments by day">
</p>
<p align="center">
  <img src="docs/images/screens/insights.png" width="31%" alt="Insights, with highlights and a spending pace chart">
  <img src="docs/images/screens/wealth.png" width="31%" alt="Wealth, showing current holdings, the amount planned this month and emergency fund coverage">
  <img src="docs/images/screens/goal.png" width="31%" alt="A goal, with progress, the expected date and the monthly amount needed">
</p>
<p align="center"><sub>The video and screenshots use sample data.</sub></p>

## Features

- **Know what's left.** Home shows what will still be in your account at month end, after spending, bills and investments.
- **Log a spend in seconds.** Type the amount and choose a category or **Other**. Tap **More categories** if you need the full list. You can start from a home screen shortcut or Quick Settings tile and tap **Undo** while the confirmation is visible.
- **Mark bills paid with one tap.** Change or skip a fixed cost for a single month without touching your plan.
- **Plan each month.** Set your income, costs and investments from this month on. Preview next month and edit a variable cost to see how much cash you'll have left and which goals could finish sooner or later. The new amount starts next month and lasts until the next scheduled change or the cost ends.
- **Save toward goals.** Link investments or use your monthly surplus to save for a house, a car or a trip. Before you save a budget change, check whether you could fall short by your deadline. Cash includes spending you've already recorded, while goals follow your recurring budget. In **Goals**, compare your estimated finish with the target date you set. Changing your budget leaves that target intact.
- **See your patterns.** Compare spending by category and month, and check your pace. In **Insights → Wealth**, see what you plan to invest this month and how your scheduled contributions could grow over 1 to 30 years.
- **Track money you lend.** Record who owes you, and put full or partial repayments back wherever you like.
- **Light and dark themes** that follow your phone.

## Install

Ample needs Android 10 or newer.

1. Open the [fork releases](https://github.com/joydas65/ample/releases) and download `ample-joy.apk` from a signed release. The Actions candidate cannot be installed.
2. Open the file, and allow installs from your browser if Android asks.

Ample (Joy) installs separately from the [official app](https://github.com/Drakunal/ample/releases/latest). Keep the original installed and use a private backup to move your plan. Future fork updates use the same fork signing key.

To hear about new versions, add `https://github.com/joydas65/ample` to [Obtainium](https://github.com/ImranR98/Obtainium), a free app that installs and updates apps straight from GitHub.

## Privacy and backups

Ample stores your plan on your device and uploads nothing. Backups contain financial details in plain text. Keep them somewhere private and never attach them to an issue.

- **Android** checks for changes about every 12 hours. If the last file still exists and nothing has changed, Ample skips the duplicate. It keeps the latest 30 backups plus the first of each month in `Documents/Ample`. Android may also include app data in Google’s device backup if enabled.
- **iPhone development build** offers manual **Save to Files** and **Restore from Files** in **Plan → Backup**. Save a separate copy before deleting the app. A destination such as iCloud Drive may sync the file to other devices.
- **Browser** users can copy a backup or restore a file or pasted text in **Plan → Backup**.

To move a plan, keep the original backup until you have reviewed the replacement and reopened the app. The [iPhone guide](ios/README.md#move-a-plan-through-files) covers file limits, previews and Undo.

Keep a separate backup before moving to an older version. Versions before [scheduled changes were protected](https://github.com/Drakunal/ample/pull/5) can drop next month’s amounts when you edit this month’s plan.

## Development

Ample is plain HTML, CSS and JavaScript with no framework. [Capacitor](https://capacitorjs.com) wraps the same app for Android and the [iPhone development target](ios/README.md).

```bash
npm install
npm run serve          # preview at http://localhost:5191
npx cap sync android   # copy the web app into the Android project
```

| Folder | What's inside |
| --- | --- |
| `www/` | The app itself |
| `android/` | The Android project: backups, shortcut and Quick Settings tile |
| `ios/` and `ios-support/` | The iPhone project, Files picker and private storage |
| `design/` | Icon source files |

Pushes to `release/android-fork` build an unsigned APK on `joydas65/ample`. Signing and verification happen locally. Follow the [fork release guide](docs/android-fork.md).

The fork release uses application ID `com.joydas65.ample` and the original Java namespace `com.drakunal.nest`. Planned work is in [BACKLOG.md](BACKLOG.md).

## Contributing

Bug reports, ideas and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md), or [open an issue](../../issues/new/choose).

## License

Ample is open source under the [MIT License](LICENSE). The bundled fonts, Newsreader and Figtree, use the SIL Open Font License; their licence files are in `www/fonts/`.
