# Firebase Realtime Database Setup Guide

## Problems Fixed ✅
1. **Missing Firebase Admin SDK** - Added `firebase-admin` to requirements.txt
2. **No Database Integration** - Added code to write bills and products to Firebase
3. **Error Handling** - Added try-catch blocks to handle Firebase errors gracefully
4. **Fallback Support** - App still works with local JSON files if Firebase is unavailable

## Step 1: Get Service Account Key

1. Go to **Firebase Console**: https://console.firebase.google.com/
2. Select **AROGHIYAULLAGAM** project
3. Click ⚙️ **Settings** (gear icon) → **Project settings**
4. Go to **Service Accounts** tab
5. Click **Generate New Private Key** (blue button)
6. A JSON file will download: **`serviceAccountKey.json`**

## Step 2: Add Service Account Key to Project

1. Place the downloaded **`serviceAccountKey.json`** file in your project root:
   ```
   c:\Users\Admin\Desktop\aroghiya ullagam\AroghiyaUllagam\serviceAccountKey.json
   ```

## Step 3: Configure Firebase Database Rules

1. Go to **Firebase Console** → **AROGHIYAULLAGAM** project
2. Click **Realtime Database** in left menu
3. Go to **Rules** tab
4. Replace the rules with this (to allow authenticated writes):

```json
{
  "rules": {
    "bills": {
      ".read": true,
      ".write": true,
      "$uid": {
        ".validate": "newData.hasChildren(['id', 'date', 'items', 'total'])"
      }
    },
    "products": {
      ".read": true,
      ".write": true,
      "$uid": {
        ".validate": "newData.hasChildren(['id', 'name', 'price'])"
      }
    }
  }
}
```

5. Click **Publish** to save rules

## Step 4: Install Dependencies

Run this command in terminal:
```bash
pip install -r requirements.txt
```

## Step 5: Restart the App

```bash
python app.py
```

## Testing Firebase Integration

1. **Add a Product** - Go to Products page and add a product
2. **Check Firebase Console**:
   - Go to **Realtime Database** → **Data** tab
   - Look for **`products`** node - your product should be there
3. **Create a Bill** - Make a billing transaction
4. **Check Firebase Console**:
   - Look for **`bills`** node - your bill should be there

## Common Issues & Fixes

### ❌ "FileNotFoundError: serviceAccountKey.json"
- **Solution**: Download the service account key and place it in the project root folder

### ❌ "Permission denied" errors on Firebase writes
- **Solution**: Update Database Rules (see Step 3 above)

### ❌ Data not appearing in Firebase
- **Solutions**:
  1. Check the browser console for errors (F12)
  2. Check the server terminal for error messages
  3. Verify Database Rules are published
  4. Check that databaseURL is correct

### ✅ Everything works!
- Local JSON files are created as backup
- Firebase Realtime Database stores data
- App shows success messages

## What Gets Synced to Firebase?

### Bills Collection
```json
{
  "bills": {
    "BILL0001": {
      "id": "BILL0001",
      "date": "2026-07-01 12:30:45",
      "customer": "John Doe",
      "items": [...],
      "total": 1000,
      "payment_mode": "Cash"
    }
  }
}
```

### Products Collection
```json
{
  "products": {
    "P0001": {
      "id": "P0001",
      "name": "Aspirin",
      "category": "Pain Relief",
      "price": 50,
      "unit": "Strip",
      "stock": 100
    }
  }
}
```

## Need Help?

If Firebase still won't work:
1. Check error messages in the server terminal
2. Verify `serviceAccountKey.json` is in the correct location
3. Make sure Firebase Realtime Database Rules are published
4. Check the Firebase Console to confirm data is being written

The app will still function with local JSON files even if Firebase fails!
