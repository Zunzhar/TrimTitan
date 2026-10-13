import ctypes
import json
import os
import shutil
import subprocess
import sys
import threading
import zipfile
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


# SECTION 1: Locate the project root and the compiled C++ engine.
# In a PyInstaller build, keep trimtitan.exe beside TrimTitanGUI.exe.
# In development, use the project's build folder.
if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
    ENGINE = APP_DIR / "trimtitan.exe"
else:
    APP_DIR = Path(__file__).resolve().parent
    PROJECT_DIR = APP_DIR.parent
    ENGINE = PROJECT_DIR / "build" / "trimtitan.exe"
BLOCK_SIZE = 1024 * 1024


class TrimTitanGUI:
    # SECTION 2: Set up the main window and shared UI state.
    def __init__(self, root):
        self.root = root
        root.title("TrimTitan — File Transfer")
        root.geometry("860x700")
        root.minsize(760, 620)
        root.configure(bg="#10131b")

        self.send_file = tk.StringVar()
        self.send_folder = tk.StringVar()
        self.chunk_kb = tk.StringVar(value="1024")
        self.receive_manifest = tk.StringVar()
        self.receive_output = tk.StringVar()
        self.status = tk.StringVar(value="Ready")
        self.busy = False

        self._style()
        self._build()

    # SECTION 3: Define the dark theme, buttons, and progress bar styles.
    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background="#10131b")
        style.configure("TLabel", background="#10131b", foreground="#eef1f8")
        style.configure("Muted.TLabel", background="#10131b", foreground="#a9b1c3")
        # Use the same TrimTitan purple accent for browse and action buttons.
        style.configure(
            "TButton",
            padding=(12, 8),
            background="#6d5ef5",
            foreground="#ffffff",
            borderwidth=0,
            focusthickness=0,
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "TButton",
            background=[
                ("disabled", "#37334f"),
                ("pressed", "#5144d4"),
                ("active", "#8176ff"),
            ],
            foreground=[("disabled", "#aaa6c9"), ("!disabled", "#ffffff")],
        )
        style.configure(
            "Accent.TButton",
            padding=(14, 10),
            background="#6d5ef5",
            foreground="#ffffff",
            borderwidth=0,
            focusthickness=0,
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "Accent.TButton",
            background=[
                ("disabled", "#37334f"),
                ("pressed", "#5144d4"),
                ("active", "#8176ff"),
            ],
            foreground=[("disabled", "#aaa6c9"), ("!disabled", "#ffffff")],
        )
        style.configure("TEntry", padding=7)
        style.configure(
            "Trim.Horizontal.TProgressbar",
            troughcolor="#303747",
            background="#7c70ff",
        )

    # SECTION 4: Build the header, Send/Receive navigation, and activity panel.
    def _build(self):
        outer = ttk.Frame(self.root, padding=22)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 18))

        tk.Label(
            header,
            text="TT",
            font=("Segoe UI", 16, "bold"),
            bg="#6d5ef5",
            fg="white",
            width=4,
            height=2,
        ).pack(side="left", padx=(0, 12))

        titles = ttk.Frame(header)
        titles.pack(side="left", fill="x", expand=True)

        tk.Label(
            titles,
            text="TrimTitan",
            font=("Segoe UI", 22, "bold"),
            bg="#10131b",
            fg="#ffffff",
        ).pack(anchor="w")

        ttk.Label(
            titles,
            text="File packaging, compression and reconstruction",
            style="Muted.TLabel",
        ).pack(anchor="w")

        engine_ready = ENGINE.exists()
        tk.Label(
            header,
            text="ENGINE READY" if engine_ready else "ENGINE NOT FOUND",
            bg="#183b32" if engine_ready else "#512c31",
            fg="#8ef0c4" if engine_ready else "#ffb3b8",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=7,
        ).pack(side="right", anchor="n")

        # The active navigation button grows and turns purple.
        nav = tk.Frame(outer, bg="#10131b")
        nav.pack(fill="x", pady=(0, 12))

        self.send_nav = tk.Button(
            nav,
            text="Send",
            command=lambda: self._select_tab("send"),
            font=("Segoe UI", 12, "bold"),
            bg="#6d5ef5",
            fg="#ffffff",
            activebackground="#8176ff",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=30,
            pady=12,
            cursor="hand2",
        )
        self.send_nav.pack(side="left", padx=(0, 10))

        self.receive_nav = tk.Button(
            nav,
            text="Receive",
            command=lambda: self._select_tab("receive"),
            font=("Segoe UI", 10),
            bg="#1b2030",
            fg="#a9b1c3",
            activebackground="#343b50",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=24,
            pady=10,
            cursor="hand2",
        )
        self.receive_nav.pack(side="left")

        self.page_area = tk.Frame(outer, bg="#10131b")
        self.page_area.pack(fill="both", expand=True)

        self.send_tab = tk.Frame(
            self.page_area, bg="#10131b", padx=20, pady=20
        )
        self.receive_tab = tk.Frame(
            self.page_area, bg="#10131b", padx=20, pady=20
        )

        self._build_send(self.send_tab)
        self._build_receive(self.receive_tab)
        self._select_tab("send")

        bottom = ttk.Frame(outer)
        bottom.pack(fill="x", pady=(18, 0))

        status_row = ttk.Frame(bottom)
        status_row.pack(fill="x", pady=(0, 8))

        ttk.Label(
            status_row, text="Progress", style="Muted.TLabel"
        ).pack(side="left")
        ttk.Label(status_row, textvariable=self.status).pack(side="right")

        self.progress = ttk.Progressbar(
            bottom,
            style="Trim.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
            maximum=100,
        )
        self.progress.pack(fill="x")

        self.log = tk.Text(
            bottom,
            height=5,
            wrap="word",
            state="disabled",
            bg="#1b2030",
            fg="#cbd3e5",
            insertbackground="#ffffff",
            relief="flat",
            padx=10,
            pady=8,
            font=("Consolas", 9),
        )
        self.log.pack(fill="x", pady=(10, 0))
        self._log("Ready. Choose Send to package a file or folder.")

    # SECTION 5: Switch between the Send and Receive screens.
    def _select_tab(self, selected):
        self.send_tab.pack_forget()
        self.receive_tab.pack_forget()

        if selected == "send":
            self.send_tab.pack(fill="both", expand=True)
            self.send_nav.configure(
                font=("Segoe UI", 12, "bold"),
                bg="#6d5ef5",
                fg="#ffffff",
                padx=30,
                pady=12,
            )
            self.receive_nav.configure(
                font=("Segoe UI", 10),
                bg="#1b2030",
                fg="#a9b1c3",
                padx=24,
                pady=10,
            )
        else:
            self.receive_tab.pack(fill="both", expand=True)
            self.receive_nav.configure(
                font=("Segoe UI", 12, "bold"),
                bg="#6d5ef5",
                fg="#ffffff",
                padx=30,
                pady=12,
            )
            self.send_nav.configure(
                font=("Segoe UI", 10),
                bg="#1b2030",
                fg="#a9b1c3",
                padx=24,
                pady=10,
            )

    # SECTION 6: Reuse a labeled text field and browse button.
    def _field(self, parent, label, variable, command, button_text):
        ttk.Label(parent, text=label).pack(anchor="w", pady=(0, 6))
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=(0, 14))
        ttk.Entry(row, textvariable=variable).pack(
            side="left", fill="x", expand=True
        )
        ttk.Button(
            row, text=button_text, command=command
        ).pack(side="left", padx=(8, 0))

    # SECTION 7: Build the Send screen with file and folder selection.
    def _build_send(self, parent):
        ttk.Label(
            parent, text="Send a file or folder", font=("Segoe UI", 16, "bold")
        ).pack(anchor="w")
        ttk.Label(
            parent,
            text=(
                "Folders are archived as ZIP files. TrimTitan then compresses "
                "when useful, splits data into chunks, and records SHA-256 checks."
            ),
            style="Muted.TLabel",
            wraplength=700,
        ).pack(anchor="w", pady=(6, 18))

        ttk.Label(parent, text="File or folder to send").pack(
            anchor="w", pady=(0, 6)
        )
        source_row = ttk.Frame(parent)
        source_row.pack(fill="x", pady=(0, 14))
        ttk.Entry(source_row, textvariable=self.send_file).pack(
            side="left", fill="x", expand=True
        )
        ttk.Button(
            source_row, text="Browse file", command=self._browse_file
        ).pack(side="left", padx=(8, 0))
        ttk.Button(
            source_row, text="Browse folder", command=self._browse_source_folder
        ).pack(side="left", padx=(8, 0))

        self._field(
            parent,
            "Package destination folder",
            self.send_folder,
            self._browse_folder,
            "Choose folder",
        )

        row = ttk.Frame(parent)
        row.pack(fill="x", pady=(0, 16))
        ttk.Label(row, text="Chunk size (KB)").pack(side="left")
        ttk.Entry(row, textvariable=self.chunk_kb, width=12).pack(
            side="left", padx=(12, 0)
        )
        ttk.Label(
            row,
            text="Larger chunks create fewer parts.",
            style="Muted.TLabel",
        ).pack(side="left", padx=(12, 0))

        self.send_button = ttk.Button(
            parent,
            text="Compress & Package",
            style="Accent.TButton",
            command=self._start_send,
        )
        self.send_button.pack(anchor="w", pady=(4, 0))

    # SECTION 8: Build the Receive screen for manifests and output destinations.
    def _build_receive(self, parent):
        ttk.Label(
            parent, text="Receive a package", font=("Segoe UI", 16, "bold")
        ).pack(anchor="w")
        ttk.Label(
            parent,
            text=(
                "Choose a package manifest and the destination for the restored "
                "file or folder."
            ),
            style="Muted.TLabel",
            wraplength=700,
        ).pack(anchor="w", pady=(6, 18))

        self._field(
            parent,
            "Package manifest",
            self.receive_manifest,
            self._browse_manifest,
            "Browse manifest",
        )
        self._field(
            parent,
            "Reconstructed file path or folder destination",
            self.receive_output,
            self._browse_output,
            "Choose output",
        )

        self.receive_button = ttk.Button(
            parent,
            text="Verify & Reconstruct",
            style="Accent.TButton",
            command=self._start_receive,
        )
        self.receive_button.pack(anchor="w", pady=(4, 0))

    # SECTION 9: Browse for source files, source folders, and package locations.
    def _browse_file(self):
        path = filedialog.askopenfilename(title="Choose a file to send")
        if path:
            self.send_file.set(path)
            if not self.send_folder.get():
                self.send_folder.set(str(Path(path).parent))

    def _browse_source_folder(self):
        path = filedialog.askdirectory(title="Choose a folder to send")
        if path:
            self.send_file.set(path)
            if not self.send_folder.get():
                self.send_folder.set(str(Path(path).parent))

    def _browse_folder(self):
        path = filedialog.askdirectory(
            title="Choose where the package folder should be created"
        )
        if path:
            self.send_folder.set(path)

    # SECTION 10: Select a manifest and suggest a suitable receive destination.
    def _browse_manifest(self):
        path = filedialog.askopenfilename(
            title="Choose TrimTitan manifest",
            filetypes=[
                ("TrimTitan manifest", "*.ttm *.manifest"),
                ("All files", "*.*"),
            ],
        )
        if not path:
            return

        self.receive_manifest.set(path)
        metadata_path = Path(path).parent / "metadata.json"
        if not metadata_path.exists():
            return

        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            name = metadata.get("original_filename", "restored_file")
            if metadata.get("is_folder", False):
                self.receive_output.set("")
            else:
                self.receive_output.set(str(Path(path).parent.parent / name))
        except (OSError, json.JSONDecodeError):
            pass

    # SECTION 11: Choose a parent directory for folders or a filename for files.
    def _browse_output(self):
        suggested = "restored_file"
        is_folder = False
        manifest_text = self.receive_manifest.get().strip()

        if manifest_text:
            metadata_path = Path(manifest_text).parent / "metadata.json"
            if metadata_path.exists():
                try:
                    metadata = json.loads(
                        metadata_path.read_text(encoding="utf-8")
                    )
                    suggested = metadata.get("original_filename", suggested)
                    is_folder = bool(metadata.get("is_folder", False))
                except (OSError, json.JSONDecodeError):
                    pass

        if is_folder:
            parent = filedialog.askdirectory(
                title="Choose where the restored folder should be created"
            )
            if parent:
                self.receive_output.set(str(Path(parent) / suggested))
        else:
            path = filedialog.asksaveasfilename(
                title="Choose reconstructed file path",
                initialfile=suggested,
                defaultextension=Path(suggested).suffix,
            )
            if path:
                self.receive_output.set(path)

    # SECTION 12: Update the activity log and progress safely from worker threads.
    def _log(self, message):
        def append():
            self.log.configure(state="normal")
            self.log.insert("end", message + "\n")
            self.log.see("end")
            self.log.configure(state="disabled")

        self.root.after(0, append)

    def _progress(self, value, message):
        self.root.after(
            0,
            lambda: (
                self.progress.configure(value=value),
                self.status.set(message),
            ),
        )
        self._log(message)

    def _set_busy(self, busy):
        self.busy = busy
        state = "disabled" if busy else "normal"
        self.send_button.configure(state=state)
        self.receive_button.configure(state=state)

    # SECTION 13: Run long packaging and reconstruction tasks without freezing the UI.
    def _run_background(self, operation):
        if self.busy:
            return

        self._set_busy(True)
        self.progress.configure(value=0)

        def worker():
            try:
                operation()
            except Exception as exc:
                self._log(f"ERROR: {exc}")
                self.root.after(
                    0,
                    lambda err=str(exc): messagebox.showerror("TrimTitan", err),
                )
                self.root.after(
                    0, lambda: self.status.set("Operation failed")
                )
            finally:
                self.root.after(0, lambda: self._set_busy(False))

        threading.Thread(target=worker, daemon=True).start()

    # SECTION 14: Call the C++ zlib compressor and fail clearly on errors.
    @staticmethod
    def _compress_file(source, destination):
        result = subprocess.run(
            [
                str(ENGINE),
                "compress",
                str(source),
                str(destination),
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        if result.returncode != 0:
            destination.unlink(missing_ok=True)
            raise RuntimeError(
                result.stderr.strip()
                or result.stdout.strip()
                or "C++ compression failed."
            )

    # SECTION 15: Copy data in blocks to avoid loading large files into memory.
    @staticmethod
    def _copy_file(source, destination):
        with source.open("rb") as src, destination.open("wb") as dst:
            shutil.copyfileobj(src, dst, length=BLOCK_SIZE)

    # SECTION 16: Validate the Send inputs before starting background packaging.
    def _start_send(self):
        source_text = self.send_file.get().strip()
        folder_text = self.send_folder.get().strip()

        if not source_text:
            messagebox.showwarning(
                "Choose a source", "Select a file or folder to send."
            )
            return

        source = Path(source_text)
        if not source.is_file() and not source.is_dir():
            messagebox.showwarning(
                "Invalid source", "Select an existing file or folder."
            )
            return

        if not folder_text or not Path(folder_text).is_dir():
            messagebox.showwarning(
                "Choose a destination",
                "Choose an existing package destination folder.",
            )
            return

        try:
            chunk_kb = int(self.chunk_kb.get())
            if chunk_kb < 1 or chunk_kb > (2**31 - 1) // 1024:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Invalid chunk size",
                "Chunk size must be a positive whole number of KB.",
            )
            return

        if not ENGINE.is_file():
            messagebox.showerror(
                "Engine not found",
                f"Could not find the C++ engine:\n{ENGINE}\nBuild the project first.",
            )
            return

        destination = Path(folder_text).resolve()
        source_resolved = source.resolve()
        if source.is_dir() and (
            destination == source_resolved or source_resolved in destination.parents
        ):
            messagebox.showwarning(
                "Invalid destination",
                "Choose a package destination outside the folder being sent.",
            )
            return

        package_dir = destination / f"{source.stem}.trimtitan"
        self._run_background(
            lambda: self._send(source, package_dir, chunk_kb)
        )

    # SECTION 17: ZIP folders with live progress, compress when beneficial, and create verified chunks.
    def _send(self, source, package_dir, chunk_kb):
        if package_dir.exists() and any(package_dir.iterdir()):
            raise RuntimeError(
                f"Package destination already exists and is not empty:\\n{package_dir}"
            )

        package_dir.mkdir(parents=True, exist_ok=True)
        is_folder = source.is_dir()
        original_name = source.name
        working_source = source

        try:
            if is_folder:
                working_source = package_dir / ".folder_contents.zip"
                self._progress(2, "Step 1/5 — Scanning folder contents")
                self._log(f"Scanning folder: {source}")

                # Count files first so ZIP progress can advance as files are archived.
                files_to_zip = [item for item in source.rglob("*") if item.is_file()]
                total_files = len(files_to_zip)
                self._log(f"Found {total_files:,} files to archive.")

                with zipfile.ZipFile(
                    working_source,
                    mode="w",
                    compression=zipfile.ZIP_DEFLATED,
                    allowZip64=True,
                ) as archive:
                    for index, item in enumerate(files_to_zip, start=1):
                        relative = item.relative_to(source)
                        archive.write(item, arcname=str(relative))
                        if index == total_files or index % max(1, total_files // 100) == 0:
                            percent = 2 + int(index / max(total_files, 1) * 18)
                            self._progress(
                                percent,
                                f"Step 1/5 — Zipping files ({index:,}/{total_files:,})",
                            )

                if total_files == 0:
                    self._log("The selected folder is empty; creating an empty-folder archive.")

                payload_uncompressed_size = working_source.stat().st_size
                self._log(
                    f"ZIP created: {payload_uncompressed_size:,} bytes."
                )
            else:
                payload_uncompressed_size = source.stat().st_size
                self._progress(5, "Step 1/5 — Preparing selected file")

            compressed_path = package_dir / ".payload.zlib"
            raw_path = package_dir / ".payload.raw"

            self._progress(25, "Step 2/5 — Compressing with C++ engine")
            self._log(f"Running C++ compression on {working_source.name}...")
            self._compress_file(working_source, compressed_path)

            input_size = working_source.stat().st_size
            compressed_size = compressed_path.stat().st_size
            self._log(
                f"C++ compressor result: {input_size:,} bytes → {compressed_size:,} bytes."
            )

            if compressed_size < input_size:
                selected_payload = package_dir / "payload.tmp"
                compressed_path.replace(selected_payload)
                compression = "zlib"
                packed_size = compressed_size
                saved_bytes = input_size - compressed_size
                self._log(
                    f"Compression kept: saved {saved_bytes:,} bytes "
                    f"({saved_bytes / input_size * 100:.1f}%)."
                )
            else:
                compressed_path.unlink(missing_ok=True)
                self._copy_file(working_source, raw_path)
                selected_payload = raw_path
                compression = "none"
                packed_size = input_size
                self._log(
                    "Compression did not reduce the size, so TrimTitan is keeping "
                    "the original data to avoid making the package larger."
                )

            self._progress(45, "Step 3/5 — Splitting into verified chunks")
            chunks_dir = package_dir / "chunks"
            manifest_path = package_dir / "manifest.ttm"

            result = subprocess.run(
                [
                    str(ENGINE),
                    "pack",
                    str(selected_payload),
                    str(chunks_dir),
                    str(chunk_kb),
                    str(manifest_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            if result.returncode != 0:
                raise RuntimeError(
                    result.stderr.strip()
                    or result.stdout.strip()
                    or "Chunk packaging failed."
                )

            if result.stdout.strip():
                self._log(result.stdout.strip())

            metadata = {
                "format": "TRIMTITAN_GUI_PACKAGE_V1",
                "original_filename": original_name,
                "is_folder": is_folder,
                "original_size": source.stat().st_size if not is_folder else None,
                "payload_uncompressed_size": payload_uncompressed_size,
                "payload_size": packed_size,
                "compression": compression,
                "chunk_size_kb": chunk_kb,
            }
            (package_dir / "metadata.json").write_text(
                json.dumps(metadata, indent=2), encoding="utf-8"
            )

            selected_payload.unlink(missing_ok=True)
            raw_path.unlink(missing_ok=True)
            compressed_path.unlink(missing_ok=True)
            if is_folder:
                working_source.unlink(missing_ok=True)

            self._progress(90, "Step 4/5 — Saving package metadata")
            ratio = (packed_size / input_size * 100) if input_size else 100.0
            self._log(f"Package saved to: {package_dir}")
            self._log(
                f"Payload size: {packed_size:,} bytes; retained: {ratio:.1f}%."
            )
            self._progress(100, "Send complete")

            self.root.after(
                0,
                lambda: messagebox.showinfo(
                    "Package ready",
                    f"TrimTitan package created:\\n{package_dir}\\n\\n"
                    f"Source: {original_name}\\n"
                    f"Folder: {'Yes' if is_folder else 'No'}\\n"
                    f"Compression: {compression}\\n"
                    f"Payload size: {packed_size:,} bytes",
                ),
            )
        except Exception:
            if is_folder and working_source != source:
                working_source.unlink(missing_ok=True)
            raise

    # SECTION 18: Validate Receive inputs and choose the correct output behavior.
    def _start_receive(self):
        manifest_text = self.receive_manifest.get().strip()
        output_text = self.receive_output.get().strip()

        if not manifest_text or not Path(manifest_text).is_file():
            messagebox.showwarning(
                "Choose a manifest", "Select an existing TrimTitan manifest."
            )
            return

        if not output_text:
            messagebox.showwarning(
                "Choose output", "Choose where the restored data should be saved."
            )
            return

        if not ENGINE.is_file():
            messagebox.showerror(
                "Engine not found", f"Could not find the C++ engine:\n{ENGINE}"
            )
            return

        manifest = Path(manifest_text)
        metadata_path = manifest.parent / "metadata.json"
        if not metadata_path.is_file():
            messagebox.showerror(
                "Package metadata missing",
                "metadata.json was not found beside the manifest. Select a package created by the TrimTitan GUI.",
            )
            return

        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            messagebox.showerror("Invalid metadata", str(exc))
            return

        output = Path(output_text)
        is_folder = bool(metadata.get("is_folder", False))

        if is_folder:
            if output.exists():
                messagebox.showwarning(
                    "Folder already exists",
                    "The destination folder already exists. Choose a new folder name or another parent directory.",
                )
                return
        elif output.exists():
            if not output.is_file() or not messagebox.askyesno(
                "Overwrite file?",
                f"This file already exists:\n{output}\n\nReplace it?",
            ):
                return

        self._run_background(
            lambda: self._receive(manifest, metadata_path, output)
        )

    # SECTION 19: Reconstruct chunks, decompress with C++, and restore files or folders.
    def _receive(self, manifest, metadata_path, output):
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

        if metadata.get("format") != "TRIMTITAN_GUI_PACKAGE_V1":
            raise RuntimeError("Unsupported or invalid TrimTitan package metadata.")

        compression = metadata.get("compression")
        if compression not in ("none", "zlib"):
            raise RuntimeError("Unsupported compression method in package metadata.")

        is_folder = bool(metadata.get("is_folder", False))
        output.parent.mkdir(parents=True, exist_ok=True)
        temp_payload = output.parent / (output.name + ".trimtitan-payload.tmp")
        temp_output = output.parent / (output.name + ".trimtitan-output.tmp")
        created_output_dir = False

        try:
            self._progress(10, "Step 1/4 — Reading package metadata")
            self._progress(25, "Step 2/4 — Verifying chunks and reconstructing payload")

            result = subprocess.run(
                [
                    str(ENGINE),
                    "reconstruct",
                    str(manifest),
                    str(temp_payload),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode != 0:
                raise RuntimeError(
                    result.stderr.strip()
                    or result.stdout.strip()
                    or "Reconstruction failed."
                )
            if result.stdout.strip():
                self._log(result.stdout.strip())

            if compression == "zlib":
                self._progress(65, "Step 3/4 — Decompressing with C++ engine")
                result = subprocess.run(
                    [
                        str(ENGINE),
                        "decompress",
                        str(temp_payload),
                        str(temp_output),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if result.returncode != 0:
                    raise RuntimeError(
                        result.stderr.strip()
                        or result.stdout.strip()
                        or "C++ decompression failed."
                    )
                if result.stdout.strip():
                    self._log(result.stdout.strip())
            else:
                self._progress(65, "Step 3/4 — Preparing reconstructed data")
                self._copy_file(temp_payload, temp_output)

            expected_size = metadata.get("payload_uncompressed_size")
            actual_size = temp_output.stat().st_size
            if isinstance(expected_size, int) and actual_size != expected_size:
                raise RuntimeError(
                    f"Payload size check failed: expected {expected_size:,} bytes, "
                    f"got {actual_size:,} bytes."
                )

            if is_folder:
                self._progress(85, "Step 4/4 — Safely extracting ZIP archive")
                output.mkdir(parents=True, exist_ok=False)
                created_output_dir = True

                with zipfile.ZipFile(temp_output, "r") as archive:
                    destination = output.resolve()
                    for member in archive.infolist():
                        target = (destination / member.filename).resolve()
                        if not target.is_relative_to(destination):
                            raise RuntimeError(
                                "Unsafe path inside ZIP archive; extraction stopped."
                            )
                    archive.extractall(destination)

                self._log(f"Folder restored to: {output}")
                success_message = f"Folder restored successfully:\n{output}"
            else:
                self._progress(90, "Step 4/4 — Saving file to selected path")
                os.replace(temp_output, output)
                self._log(f"Reconstructed file saved to: {output}")
                success_message = f"File reconstructed successfully:\n{output}"

            self._progress(100, "Receive complete")
            self.root.after(
                0,
                lambda msg=success_message: messagebox.showinfo(
                    "Receive complete", msg
                ),
            )
        except Exception:
            if created_output_dir:
                shutil.rmtree(output, ignore_errors=True)
            raise
        finally:
            temp_payload.unlink(missing_ok=True)
            temp_output.unlink(missing_ok=True)


# SECTION 20: Enable Windows DPI scaling and start the Tkinter event loop.
def main():
    if os.name == "nt":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except (AttributeError, OSError):
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except (AttributeError, OSError):
                pass

    root = tk.Tk()
    TrimTitanGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
