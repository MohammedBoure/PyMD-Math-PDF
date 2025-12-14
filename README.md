# PyMD-Math-PDF

A robust Python tool to convert **Markdown** files into professional **PDF** documents. It specifically handles **LaTeX mathematical equations** by rendering them as high-quality images embedded directly into the PDF.

## 🚀 Features

* **Markdown to PDF:** Converts standard Markdown syntax (headers, lists, tables, bold/italic) to PDF.
* **LaTeX Support:** Renders mathematical formulas using `matplotlib`:
    * Inline math: `$ E = mc^2 $`
    * Block math: `$$\int_0^\infty x^2 dx$$`
* **Custom Fonts:** Automatic downloading and embedding of fonts (default: *Amiri*), supporting Unicode.
* **CSS Styling:** Clean, readable default styling for A4 paper layout.
* **Image Handling:** Supports embedding images encoded in Base64 or from local paths.

## 📂 Project Structure

```text
.
├── main.py              # The core script logic
├── example.md           # Input Markdown file (demonstration)
├── example.pdf          # Output PDF file
├── Amiri-Regular.ttf    # Font file (auto-downloaded if missing)
└── README.md            # Project documentation
```

## 🛠️ Installation

Ensure you have Python installed. Then, install the required dependencies using pip:

```bash
pip install markdown xhtml2pdf beautifulsoup4 pillow matplotlib reportlab
```

Note: `reportlab` is usually installed automatically by `xhtml2pdf`, but `matplotlib` is essential for rendering the math equations.

## 📖 Usage

1.  **Prepare your Markdown file:** Create a file named `input.md` (or edit the script to point to `example.md`).
2.  **Run the script:**
    ```bash
    python main.py
    ```
3.  **Check Output:** The script will generate `output.pdf` (or the name specified in the script).

### How to write Math

The script uses standard LaTeX delimiters:

*   **Inline:** Wrap your equation in single dollar signs `$`.

    Example: The value of $\pi$ is approx 3.14.

*   **Block:** Wrap your equation in double dollar signs `$$`.

    Example:
    ```markdown
    $$
    f(x) = \frac{1}{\sigma\sqrt{2\pi}} e^{-\frac{1}{2}(\frac{x-\mu}{\sigma})^2}
    $$
    ```

## ⚙️ Configuration

You can modify `main.py` to change settings:

*   **Font:** Change the `FONT_URL` or `FONT_FILENAME` variables to use a different TrueType font (e.g., Roboto, OpenSans).
*   **Input/Output Files:** Update the `convert("input.md", "output.pdf")` line at the bottom of the script.
*   **Styling:** Edit the `css` string inside the `convert` function to adjust margins, font sizes, or colors.

## ⚠️ Notes

*   **Math Rendering:** Equations are converted to high-resolution JPEG images using `matplotlib` and embedded into the HTML before PDF conversion. This ensures complex formulas render correctly even if the PDF viewer lacks specific math fonts.
*   **Performance:** Generating many complex equations may take a few seconds as each equation is plotted and saved as an image in memory.

## 📄 License

This project is open-source. Feel free to modify and distribute.