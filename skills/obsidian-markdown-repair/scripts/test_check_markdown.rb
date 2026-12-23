#!/usr/bin/env ruby
# frozen_string_literal: true
require 'minitest/autorun'
require 'tmpdir'
require 'open3'
require 'rbconfig'

class MarkdownCheckerTest < Minitest::Test
  CHECKER = File.join(__dir__, 'check_markdown.rb')
  FIXER = File.join(__dir__, 'fix_dataview_inline_code.rb')

  def check(text)
    Dir.mktmpdir('markdown-check-') do |dir|
      path = File.join(dir, 'note.md')
      File.write(path, text)
      out, err, status = Open3.capture3(RbConfig.ruby, CHECKER, path)
      [status.success?, out + err]
    end
  end

  def fix(text, write: true)
    Dir.mktmpdir('markdown-fix-') do |dir|
      path = File.join(dir, 'note.md')
      File.write(path, text)
      args = [RbConfig.ruby, FIXER]
      args << '--write' if write
      args << path
      out, err, status = Open3.capture3(*args)
      [status.success?, out + err, File.read(path)]
    end
  end

  def test_valid_markdown
    ["> [!missing] 原圖片已遺失\n\n## 下一段\n",
     "> [!tip]\n> 正常內容\n", "> [!info] 單行提示",
     '[outer [inner]](https://example.com)',
     '[\[3\]](https://example.com)',
     '[[存在的筆記|別名]] 與 ![[圖片.png]]',
     '| [[筆記\|別名]] | 內容 |',
     "```text\n[[未閉合範例\n```\n",
     '`= this.file.name` <kbd>==</kbd>'].each do |text|
      ok, output = check(text)
      assert ok, "#{text.inspect}: #{output}"
    end
  end

  def test_invalid_markdown
    {'[[未閉合' => 'unclosed wikilink',
     '孤立]]' => 'without opening',
     ']][[錯序' => 'without opening',
     '[[外層 [[內層]]' => 'nested wikilink',
     "```js\nlet x = 1;\n" => 'unclosed ```',
     '`=>`' => 'suspicious inline code',
     '`==`' => 'suspicious inline code',
     '<code>==</code>' => 'HTML <code>',
     "---\ntitle: 沒有結尾\n" => 'frontmatter has no closing'}.each do |text, message|
      ok, output = check(text)
      refute ok, text.inspect
      assert_includes output, message
    end
  end

  def test_fix_dataview_ignores_html_code_inside_backticks
    input = "Example `<code>=foo</code>` and real <code>=bar</code> and `` `<code>=baz</code>` ``\n"
    ok, _output, result = fix(input, write: true)
    assert ok
    assert_equal "Example `<code>=foo</code>` and real <kbd>=bar</kbd> and `` `<code>=baz</code>` ``\n", result

    only_backtick = "Keep `<code>=foo</code>` untouched\n"
    ok_dry, _out_dry, unchanged = fix(only_backtick, write: false)
    assert ok_dry
    assert_equal only_backtick, unchanged
  end

  def test_fix_dataview_exits_nonzero_on_missing_file
    Dir.mktmpdir('markdown-missing-') do |dir|
      missing = File.join(dir, 'does-not-exist.md')
      _out, err, status = Open3.capture3(RbConfig.ruby, FIXER, missing)
      refute status.success?
      assert_includes err, 'file not found'

      _out_w, err_w, status_w = Open3.capture3(RbConfig.ruby, FIXER, '--write', missing)
      refute status_w.success?
      assert_includes err_w, 'file not found'
    end
  end
end
