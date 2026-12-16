"""Exercise the local workspace with Chromium. No external services required."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser_check import preview, listen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--chromium')
    parser.add_argument('--screenshot')
    args = parser.parse_args()
    with sync_playwright() as p, preview() as base:
        browser = p.chromium.launch(executable_path=args.chromium)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000}, color_scheme='light', accept_downloads=True)
        errors = []
        listen(page, errors)
        page.on('dialog', lambda dialog: dialog.accept())
        page.goto(base + '/lab/')
        assert page.locator('#workspace').is_visible()
        def command(value):
            page.locator('#shell-command').fill(value)
            page.locator('#shell-command').press('Enter')
        def app(value):
            page.locator('[data-app="' + value + '"]').click()
        command('mkdir test')
        command('cd test')
        command('echo bonjour > a.txt')
        command('cat a.txt')
        assert 'bonjour' in page.locator('#shell-output').inner_text()
        command('js console.log(6 * 7, self.origin)')
        expect(page.locator('#shell-output')).to_contain_text('42 null')
        expect(page.locator('#workspace-status')).to_contain_text('terminé')
        command('js try { indexedDB.open(\"x\"); } catch (e) { console.log(e.name); }')
        expect(page.locator('#shell-output')).to_contain_text('SecurityError')
        expect(page.locator('#workspace-status')).to_contain_text('terminé')
        command('cd /')
        app('notes')
        page.locator('#note-editor').fill('Une note <img src=x onerror=alert(1)>')
        page.locator('#save-note').click()
        app('shell')
        command('cat /notes.txt')
        assert 'Une note' in page.locator('#shell-output').inner_text()
        assert page.locator('#shell-output img').count() == 0
        app('files')
        row = page.locator('.file-row').filter(has_text='notes.txt')
        row.get_by_text('Corbeille').click()
        app('trash')
        page.get_by_role('button',name='Restaurer').click()
        app('files')
        assert page.locator('.file-row').filter(has_text='notes.txt').count() == 1
        app('code')
        page.locator('#code-path').fill('/hello.js')
        page.locator('#code-editor').fill('console.log("editor works", 3 ** 3);')
        page.locator('#run-code').click()
        expect(page.locator('#shell-output')).to_contain_text('editor works 27')
        expect(page.locator('#workspace-status')).to_contain_text('terminé')
        app('files')
        with page.expect_download() as dl:
            page.locator('#export-all').click()
        assert dl.value.suggested_filename == 'terminal-session.json'
        assert 'editor works' in Path(dl.value.path()).read_text(encoding='utf-8')
        if args.screenshot:
            page.screenshot(path=args.screenshot)
        page.locator('#reset-session').click()
        app('files')
        assert page.locator('.file-row').filter(has_text='test/').count() == 0
        assert page.locator('.file-row').filter(has_text='notes.txt').count() == 1
        assert not errors, errors
        browser.close()
    print('OK: shell, shared files, editor, JS worker (opaque origin), storage isolation, trash, export and reset.')

if __name__ == '__main__':
    main()
