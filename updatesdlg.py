"""Help > Check for updates, and the check once a day when the program starts
(Settings > Windows and errors)."""

import datetime
import threading
import webbrowser

import i18n
import wx
import tradoptions
import updates
import version


def megabytes(size):
	return '%.1f MB' % (size/1e6) if size < 1e7 else '%.0f MB' % (size/1e6)


class UpdateDlg(wx.Dialog):
	"""A new version: what is new, and Update now / Later / Skip this version."""

	def __init__(self, parent, update):
		super().__init__(parent, title=i18n.tr('New version'), style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
		self.update = update
		self.file = update.file() if updates.installable() else None
		self.cancelled = False
		self.downloading = False
		title = wx.StaticText(self, -1, i18n.tr('Morinus Traditional %s is available') % update.version)
		title.SetFont(title.GetFont().Bold().Scaled(1.2))
		about = i18n.tr('You have version %s.') % version.VERSION+' '
		if self.file is not None:
			about += i18n.tr('The update is %s. Your charts, settings and places are kept.') % megabytes(self.file['size'])
		else:
			about += i18n.tr('Download it from the web page. Your charts, settings and places are kept.')
		text = wx.StaticText(self, -1, about)
		text.Wrap(460)
		notes = wx.TextCtrl(self, -1, '\n'.join('•  '+n for n in update.notes), size=(460, 170), style=wx.TE_MULTILINE | wx.TE_READONLY)
		self.gauge = wx.Gauge(self, -1, 1000)
		self.gauge.Hide()
		self.skip = wx.Button(self, -1, i18n.tr('Skip this version'))
		self.later = wx.Button(self, wx.ID_CANCEL, i18n.tr('Later'))
		self.ok = wx.Button(self, wx.ID_OK, i18n.tr('Update now' if self.file is not None else 'Open the web page'))
		self.ok.SetDefault()

		layout = wx.BoxSizer(wx.VERTICAL)
		layout.Add(title, 0, wx.ALL, 12)
		layout.Add(text, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 12)
		if update.notes:
			layout.Add(notes, 1, wx.EXPAND | wx.LEFT | wx.RIGHT, 12)
		else:
			notes.Hide()
		layout.Add(self.gauge, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 12)
		buttons = wx.BoxSizer(wx.HORIZONTAL)
		buttons.Add(self.skip, 0)
		buttons.AddStretchSpacer()
		buttons.Add(self.later, 0, wx.RIGHT, 8)
		buttons.Add(self.ok, 0)
		layout.Add(buttons, 0, wx.EXPAND | wx.ALL, 12)
		self.SetSizerAndFit(layout)
		self.skip.Bind(wx.EVT_BUTTON, self.onSkip)
		self.ok.Bind(wx.EVT_BUTTON, self.onOK)
		self.later.Bind(wx.EVT_BUTTON, self.onLater)
		self.Bind(wx.EVT_CLOSE, self.onLater)
		self.CentreOnParent()

	def onSkip(self, event):
		updates.remember(skipped=self.update.version)
		self.EndModal(wx.ID_CANCEL)

	def onLater(self, event):
		self.cancelled = True
		if not self.downloading:	# otherwise when the download has stopped
			self.EndModal(wx.ID_CANCEL)

	def onOK(self, event):
		if self.file is None:
			webbrowser.open(self.update.page)
			self.EndModal(wx.ID_CANCEL)
			return
		self.downloading = True
		self.ok.Disable()
		self.skip.Disable()
		self.later.SetLabel(i18n.tr('Cancel'))
		self.gauge.Show()
		self.Fit()

		def progress(done, total):
			wx.CallAfter(lambda: self and self.gauge.SetValue(int(1000*done/total)))
			return not self.cancelled

		def work():
			path = error = None
			try:
				path = updates.download(self.update, self.file, progress)
			except updates.UpdateError as exc:
				error = str(exc)
			except Exception as exc:	# e.g. no room on the disk
				error = str(exc)
			wx.CallAfter(lambda: self and self.onDownloaded(path, error))
		threading.Thread(target=work, daemon=True).start()

	def onDownloaded(self, path, error):
		self.downloading = False
		if path is not None and not self.cancelled:
			updates.installAtExit(path)
			self.EndModal(wx.ID_OK)
			return
		if path is not None:
			updates.remove(path)
		if error is not None and not self.cancelled:
			wx.MessageBox(i18n.tr(error), i18n.tr('New version'), wx.OK | wx.ICON_WARNING, self)
		self.EndModal(wx.ID_CANCEL)


def offer(frame, update):
	dlg = UpdateDlg(frame, update)
	ok = dlg.ShowModal() == wx.ID_OK
	dlg.Destroy()
	if ok:
		# closes the program as File > Exit, asking about an unsaved chart
		if not frame.Close():
			updates.forget()	# the user went back to the chart


def _ask(answer):
	"""Looks up the latest version in the background; answer(update, error)."""
	def work():
		update = error = None
		try:
			update = updates.latest()
		except updates.UpdateError as exc:
			error = str(exc)
		wx.CallAfter(answer, update, error)
	threading.Thread(target=work, daemon=True).start()


def check(frame):
	"""Help > Check for updates."""
	def answer(update, error):
		if not frame:
			return
		if error is not None:
			wx.MessageBox(i18n.tr(error), i18n.tr('Check for updates'), wx.OK | wx.ICON_WARNING, frame)
		elif update.newer():
			offer(frame, update)
		else:
			wx.MessageBox(i18n.tr('You have the latest version, %s.') % version.VERSION, i18n.tr('Check for updates'), wx.OK | wx.ICON_INFORMATION, frame)
	_ask(answer)


def atStart(frame):
	"""Once a day, silent unless there is something new."""
	if not tradoptions.get('upd_check') or not updates.due():
		return

	def answer(update, error):
		if update is None or not frame:
			return	# no internet: tried again at the next start
		updates.remember(checked=datetime.date.today().isoformat())
		# not over a dialog the user has opened meanwhile
		busy = any(isinstance(w, wx.Dialog) and w.IsShown() for w in wx.GetTopLevelWindows())
		if updates.wanted(update) and not busy:
			offer(frame, update)
	_ask(answer)
