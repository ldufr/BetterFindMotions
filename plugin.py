import sublime
import sublime_plugin
import re
import sys

_MATCH_LINE = re.compile('^ +(\d+).*$')
_MATCH_FILE = re.compile('^(.+):$')

class FindMotionsOpenFileCommand(sublime_plugin.TextCommand):
    def get_file_and_line(self, sel):
        region = self.view.line(sel)
        text = self.view.substr(region)
        result = _MATCH_LINE.match(text)
        if not result:
            return None
        line = result.group(1)

        region = self.view.line(region.begin() - 1)
        while 0 < region.begin():
            text = self.view.substr(region)
            result = _MATCH_FILE.match(text)
            if result:
                file = result.group(1)
                return file, line
            region = self.view.line(region.begin() - 1)
        return None

    def open_file(self, file, line):
        self.view.window().open_file(f'{file}:{line}', sublime.ENCODED_POSITION)

    def run(self, edit):
        for sel in self.view.sel():
            result = self.get_file_and_line(sel)
            if result:
                self.open_file(*result)

class FindMotionsMoveSelection(sublime_plugin.TextCommand):
    def select(self, sel):
        self.view.sel().clear()
        self.view.sel().add(sel)
        self.view.show(sel, show_surrounds=False)

    def run(self, edit, forward=True):
        sel = self.view.sel()[0]
        matches = self.view.get_regions('match')

        if forward:
            for match in matches:
                if sel.end() <= match.begin():
                    self.select(match)
                    break
            else:
                self.select(matches[0])
        else:
            for match in matches[::-1]:
                if match.begin() < sel.begin():
                    self.select(match)
                    break
                self.select(matches[-1])
