(ai-generated human-curated doc)

(for general info about addon, see [README.md](README.md))

# AnkiDecklets user guide

AnkiDecklets lets you save lists now and turn them into Anki cards later. Each saved list is a **stack**. For example, you can save a stack for each vocabulary lesson and import one lesson at a time.

After installing the add-on, restart Anki and open **Tools → AnkiDecklets**.

## Your first stack

### Save three word pairs

1. Choose **Add stack from text input...**
2. In **Name**, enter **Breakfast**. Paste these three lines into the **Input field**. Each line has a Spanish term, a comma and its English translation.

   ```csv
   el pan,bread
   la leche,milk
   el café,coffee
   ```

    ![3 words pair in the textbox.](images/scr1.png)


3. Click **Add**. AnkiDecklets saves the stack without changing any of your decks.

### Find and preview your stack

1. Choose **Tools → AnkiDecklets → Import stack to deck...**
2. Select **Breakfast** under **Available stacks**. Check the three lines on the right.

   ![Breakfast selected on the left and all three word pairs visible on the right.](images/scr2.png)

3. Leave **Delete after import** unchecked. Click **Import** to open Anki’s import window. You can still cancel and keep the stack for later.

### Choose a deck and finish in Anki

1. Choose a deck and select the **Basic** note type.
2. Check that the preview shows two columns. If you see only one, choose a comma as the separator. Match column 1 (*el pan*) to **Front** and column 2 (*bread*) to **Back**.

   ![Front uses column 1 (el pan) and Back uses column 2 (bread).](images/scr3.png)

3. If you want to leave existing notes unchanged, choose to ignore duplicates.
4. Click **Import** in Anki. If all three words are new, the summary should show three new notes. Open your deck to study the cards.

## Manage your stacks

Open **Tools → AnkiDecklets** to find these commands.

### Add a file or copied rows

- Choose **Add stack from .csv file...** and click **Browse...** to select a UTF-8 `.csv` file. Check the name and preview, then click **Add**.
- Copy rows from a spreadsheet and choose **Add stack from clipboard**. AnkiDecklets saves them immediately as **(stack from clipboard)**. To give the stack your own name, choose **Add stack from text input...** and paste the rows there.

Editing the original file leaves the stack unchanged. Add the revised list under a new name and check its preview before deleting the old stack.

### Import a random stack

Choose **Import random stack to deck...** and check the stack name. Click **Yes** to open Anki’s import window or **No** to cancel. Any stack you keep can come up again.

### Keep or delete a stack

**Deleting a stack is permanent.** It removes the saved copy from AnkiDecklets. Your original file and any cards already in Anki stay intact.

- AnkiDecklets keeps stacks by default. If you select **Delete after import**, check Anki’s summary and the stack name before confirming deletion. Choose **No** to keep the stack.
- To remove a stack without importing it, open **Import stack to deck...** and right-click the stack. Choose **Delete stack**, check the name and confirm.

### Back up your stacks

Before switching computers or uninstalling AnkiDecklets, back up your Anki collection and the add-on’s `user_files` folder. The collection stores the stack list, and the folder contains the CSV files.

To find the folder, open **Tools → Add-ons**, select **AnkiDecklets** and click **View Files**.

## Troubleshooting

| What you see | What to do |
| --- | --- |
| AnkiDecklets is missing from Tools | Check that AnkiDecklets is enabled under **Tools → Add-ons**, then restart Anki. |
| The deck is empty after clicking **Add** | **Add** saves the stack for later. [Select the stack](#find-and-preview-your-stack) and finish the import in Anki. |
| A warning follows the success message | The stack was saved. Check the rows for empty cells, inconsistent separators or extra columns before importing. |
| Fewer new cards than expected | AnkiDecklets counts rows in the stack. Check Anki’s summary for notes it updated or skipped. |
| The preview says a file is missing | Restore the CSV from backup to `user_files` under the same filename, or add the original list again. |

[List of known bugs](KNOWN-BUGS.md).

For more on field mapping and duplicates, see [Importing text files in Anki](https://docs.ankiweb.net/manual/importing/text-files).
