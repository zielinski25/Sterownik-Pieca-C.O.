package com.picommander.app.ui.screens

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.picommander.app.core.Format
import com.picommander.app.core.RemoteFile
import com.picommander.app.ui.AppModel
import com.picommander.app.ui.EmptyState
import com.picommander.app.ui.GradientButton
import com.picommander.app.ui.IconCircle
import com.picommander.app.ui.MonoText
import com.picommander.app.ui.Note
import com.picommander.app.ui.Pal
import com.picommander.app.ui.Pill
import com.picommander.app.ui.Screen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FilesScreen(model: AppModel) {
    val d = model.current
    val ctx = LocalContext.current

    var selected by remember { mutableStateOf<RemoteFile?>(null) }
    var editing by remember { mutableStateOf<RemoteFile?>(null) }
    var editText by remember { mutableStateOf("") }
    var renaming by remember { mutableStateOf<RemoteFile?>(null) }
    var newName by remember { mutableStateOf("") }
    var toDelete by remember { mutableStateOf<RemoteFile?>(null) }
    var showMkdir by remember { mutableStateOf(false) }
    var mkdirName by remember { mutableStateOf("") }
    var pendingDownload by remember { mutableStateOf<RemoteFile?>(null) }

    val uploadLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.GetContent()
    ) { uri ->
        if (uri != null) {
            try {
                val ins = ctx.contentResolver.openInputStream(uri)
                if (ins != null) {
                    model.uploadTo(ins, model.displayNameOf(uri))
                } else {
                    model.toast = "Nie udało się otworzyć pliku"
                }
            } catch (ex: Exception) {
                model.toast = "BŁĄD: ${ex.message}"
            }
        }
    }

    val downloadLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.CreateDocument("*/*")
    ) { uri ->
        val f = pendingDownload
        pendingDownload = null
        if (uri != null && f != null) {
            try {
                val out = ctx.contentResolver.openOutputStream(uri)
                if (out != null) {
                    model.downloadTo(f, out) {}
                } else {
                    model.toast = "Nie udało się zapisać pliku"
                }
            } catch (ex: Exception) {
                model.toast = "BŁĄD: ${ex.message}"
            }
        }
    }

    Scaffold(
        containerColor = Pal.bg,
        topBar = {
            TopAppBar(
                title = { Text("Pliki — ${d?.name ?: "?"}", fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    TextButton(onClick = { model.screen = Screen.LIST }) {
                        Text("←", fontSize = 18.sp, color = Pal.accent)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = Pal.bg,
                    titleContentColor = Pal.text
                )
            )
        }
    ) { pad ->
        Column(
            Modifier
                .padding(pad)
                .fillMaxSize()
                .padding(horizontal = 12.dp)
        ) {
            // Ścieżka okruszkowa — klikalna (jak w RaspController)
            Row(
                Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState()),
                verticalAlignment = Alignment.CenterVertically
            ) {
                TextButton(onClick = {
                    model.filesPath = "/"
                    model.refreshFiles()
                }) { Text("/", color = Pal.accent, fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                var prefix = ""
                model.filesPath.trim('/').split("/").filter { it.isNotBlank() }.forEach { seg ->
                    prefix += "/$seg"
                    val target = prefix
                    Text("›", color = Pal.textDim, fontSize = 13.sp)
                    TextButton(onClick = {
                        model.filesPath = target
                        model.refreshFiles()
                    }) { Text(seg, color = Pal.accent, fontSize = 13.sp) }
                }
            }

            Row(
                Modifier.fillMaxWidth().padding(vertical = 6.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                OutlinedButton(
                    onClick = { model.goUp() },
                    contentPadding = PaddingValues(horizontal = 8.dp, vertical = 4.dp)
                ) { Text("↑ W górę", fontSize = 11.sp) }
                OutlinedButton(
                    onClick = { model.refreshFiles() },
                    contentPadding = PaddingValues(horizontal = 8.dp, vertical = 4.dp)
                ) { Text("↻ Odśwież", fontSize = 11.sp) }
                OutlinedButton(
                    onClick = { showMkdir = true },
                    contentPadding = PaddingValues(horizontal = 8.dp, vertical = 4.dp)
                ) { Text("+ Katalog", fontSize = 11.sp) }
                Button(
                    onClick = { uploadLauncher.launch("*/*") },
                    contentPadding = PaddingValues(horizontal = 8.dp, vertical = 4.dp)
                ) { Text("⬆ Wgraj", fontSize = 11.sp) }
                OutlinedButton(
                    onClick = { model.toggleFav(model.filesPath) },
                    contentPadding = PaddingValues(horizontal = 8.dp, vertical = 4.dp)
                ) {
                    Text(
                        if (model.isFav(model.filesPath)) "★" else "☆",
                        fontSize = 11.sp,
                        color = Pal.warn
                    )
                }
            }

            // Ulubione foldery — skróty
            val favs = d?.favDirs ?: emptyList()
            if (favs.isNotEmpty()) {
                Row(
                    Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    favs.forEach { fav ->
                        OutlinedButton(
                            onClick = {
                                model.filesPath = fav
                                model.refreshFiles()
                            },
                            contentPadding = PaddingValues(horizontal = 8.dp, vertical = 2.dp)
                        ) {
                            Text(
                                "⭐ " + fav.substringAfterLast('/').ifBlank { "/" },
                                fontSize = 10.sp,
                                maxLines = 1
                            )
                        }
                    }
                }
            }

            // Schowek: kopiuj/przenieś → wklej tutaj
            model.fileClip?.let { clip ->
                Button(
                    onClick = { model.pasteClip() },
                    modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
                ) {
                    Text(
                        if (clip.move) "📋 Wklej — przenieś tutaj: ${clip.name}"
                        else "📋 Wklej — kopiuj tutaj: ${clip.name}",
                        fontSize = 12.sp
                    )
                }
            }

            if (model.filesBusy) {
                LinearProgressIndicator(modifier = Modifier.fillMaxWidth())
            }
            model.filesError?.let {
                Text("BŁĄD: $it", color = Pal.err, fontSize = 12.sp)
            }
            if (!model.filesBusy && model.files.isEmpty() && model.filesError == null) {
                EmptyState(
                    emoji = "\uD83D\uDCC2", // 📂
                    title = "Pusty katalog",
                    subtitle = "Możesz wgrać plik z telefonu albo utworzyć nowy katalog."
                )
            }

            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(6.dp),
                modifier = Modifier.fillMaxSize()
            ) {
                items(model.files, key = { it.path }) { f ->
                    Card(
                        colors = CardDefaults.cardColors(containerColor = Pal.surface),
                        shape = RoundedCornerShape(10.dp),
                        modifier = Modifier.clickable {
                            if (f.isDir) model.enterDir(f) else selected = f
                        }
                    ) {
                        Row(
                            Modifier.fillMaxWidth().padding(10.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            IconCircle(
                                if (f.isDir) "\uD83D\uDCC1" else "\uD83D\uDCC4",
                                if (f.isDir) Pal.accent else Pal.textDim,
                                size = 34
                            )
                            Spacer(Modifier.width(10.dp))
                            Column(Modifier.weight(1f)) {
                                Text(
                                    f.name,
                                    color = Pal.text,
                                    fontSize = 14.sp,
                                    fontWeight = FontWeight.Medium,
                                    maxLines = 1
                                )
                                Text(
                                    if (f.isDir) "katalog" else Format.bytes(f.size) +
                                            " · ${Format.date(f.modified)}",
                                    color = Pal.textDim,
                                    fontSize = 11.sp
                                )
                            }
                            TextButton(
                                onClick = { selected = f },
                                contentPadding = PaddingValues(horizontal = 6.dp, vertical = 0.dp)
                            ) { Text("⋯", fontSize = 16.sp, color = Pal.accent) }
                        }
                    }
                }
            }
        }
    }

    // --- dialog: akcje na pliku ---
    selected?.let { f ->
        AlertDialog(
            onDismissRequest = { selected = null },
            title = { Text(f.name, fontSize = 16.sp) },
            text = {
                Column {
                    Text(
                        "${Format.bytes(f.size)} · ${Format.date(f.modified)}",
                        color = Pal.textDim,
                        fontSize = 12.sp
                    )
                    MonoText(f.path, size = 11)
                    if (!f.isDir) TextButton(onClick = {
                        selected = null
                        model.loadText(f) { t ->
                            if (t != null) {
                                editText = t
                                editing = f
                            }
                        }
                    }) { Text("✏️ Edytuj tekst") }
                    if (!f.isDir) TextButton(onClick = {
                        selected = null
                        pendingDownload = f
                        downloadLauncher.launch(f.name)
                    }) { Text("⬇ Pobierz na telefon") }
                    TextButton(onClick = {
                        selected = null
                        model.fileClip = AppModel.FileClip(f.name, f.path, f.isDir, move = false)
                        model.toast = "Skopiuj — wklej w docelowym katalogu"
                    }) { Text("📄 Kopiuj") }
                    TextButton(onClick = {
                        selected = null
                        model.fileClip = AppModel.FileClip(f.name, f.path, f.isDir, move = true)
                        model.toast = "Przenieś — wklej w docelowym katalogu"
                    }) { Text("✂ Przenieś") }
                    TextButton(onClick = {
                        selected = null
                        renaming = f
                        newName = f.name
                    }) { Text("✏ Zmień nazwę") }
                    TextButton(onClick = {
                        selected = null
                        toDelete = f
                    }) { Text("🗑 Usuń", color = Pal.err) }
                }
            },
            confirmButton = {
                TextButton(onClick = { selected = null }) { Text("ZAMKNIJ") }
            }
        )
    }

    // --- dialog: edytor tekstu ---
    editing?.let { f ->
        AlertDialog(
            onDismissRequest = { editing = null },
            title = { Text("Edycja: ${f.name}", fontSize = 15.sp) },
            text = {
                OutlinedTextField(
                    value = editText,
                    onValueChange = { editText = it },
                    modifier = Modifier.fillMaxWidth().height(260.dp)
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    model.saveText(f, editText) { editing = null }
                }) { Text("ZAPISZ", color = Pal.ok) }
            },
            dismissButton = {
                TextButton(onClick = { editing = null }) { Text("ANULUJ") }
            }
        )
    }

    // --- dialog: zmiana nazwy ---
    renaming?.let { f ->
        AlertDialog(
            onDismissRequest = { renaming = null },
            title = { Text("Zmień nazwę", fontSize = 15.sp) },
            text = {
                OutlinedTextField(
                    value = newName,
                    onValueChange = { newName = it },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    model.renameFile(f, newName.trim())
                    renaming = null
                }) { Text("ZMIEŃ", color = Pal.ok) }
            },
            dismissButton = {
                TextButton(onClick = { renaming = null }) { Text("ANULUJ") }
            }
        )
    }

    // --- dialog: nowy katalog ---
    if (showMkdir) {
        AlertDialog(
            onDismissRequest = { showMkdir = false },
            title = { Text("Nowy katalog", fontSize = 15.sp) },
            text = {
                OutlinedTextField(
                    value = mkdirName,
                    onValueChange = { mkdirName = it },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    model.makeDir(mkdirName.trim())
                    mkdirName = ""
                    showMkdir = false
                }) { Text("UTWÓRZ", color = Pal.ok) }
            },
            dismissButton = {
                TextButton(onClick = { showMkdir = false }) { Text("ANULUJ") }
            }
        )
    }

    // --- dialog: potwierdzenie usunięcia ---
    toDelete?.let { f ->
        AlertDialog(
            onDismissRequest = { toDelete = null },
            title = { Text("Usunąć?", fontSize = 15.sp) },
            text = { Text("„${f.name}” zostanie trwale usunięte z urządzenia.") },
            confirmButton = {
                TextButton(onClick = {
                    model.deleteFile(f)
                    toDelete = null
                }) { Text("USUŃ", color = Pal.err) }
            },
            dismissButton = {
                TextButton(onClick = { toDelete = null }) { Text("ANULUJ") }
            }
        )
    }
}
