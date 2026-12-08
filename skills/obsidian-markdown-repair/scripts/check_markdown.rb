#!/usr/bin/env ruby
# frozen_string_literal: true

require "cgi"

if ARGV.empty?
  warn "Usage: ruby check_markdown.rb NOTE.md [NOTE.md ...]"
  exit 2
end

errors = []

def inline_code_spans(line)
  spans = []
  index = 0

  while index < line.length
    unless line[index] == "`"
      index += 1
      next
    end

    delimiter_end = index
    delimiter_end += 1 while delimiter_end < line.length && line[delimiter_end] == "`"
    delimiter = line[index...delimiter_end]
    closing = line.index(delimiter, delimiter_end)

    unless closing
      index = delimiter_end
      next
    end

    spans << line[delimiter_end...closing]
    index = closing + delimiter.length
  end

  spans
end

# Track ordinary Markdown brackets separately from wikilinks. For example,
# [outer [inner]](url) and [\[3\]](url) are not unmatched wiki closers.
def wikilink_errors(text)
  stack = []
  errors = []
  index = 0
  while index < text.length
    if text[index] == "\\"
      index += 2
      next
    end
    pair = text[index, 2]
    if pair == "[["
      errors << "nested wikilink opener" if stack.include?(:wiki)
      stack << :wiki
      index += 2
    elsif pair == "]]" && stack.last == :wiki
      stack.pop
      index += 2
    elsif text[index] == "["
      stack << :markdown
      index += 1
    elsif text[index] == "]" && stack.last == :markdown
      stack.pop
      index += 1
    elsif pair == "]]"
      errors << "wikilink closing ]] without opening [["
      index += 2
    else
      index += 1
    end
  end
  errors << "unclosed wikilink [[" if stack.include?(:wiki)
  errors
end

ARGV.each do |path|
  unless File.file?(path)
    errors << "#{path}: file not found"
    next
  end

  lines = File.readlines(path, chomp: false)
  text = lines.join

  if text.start_with?("---\n", "---\r\n")
    closing = lines[1..]&.index { |line| line.match?(/^---\s*$/) }
    errors << "#{path}: frontmatter has no closing ---" unless closing
  end

  fence = nil
  visible_lines = []

  lines.each_with_index do |line, index|
    line_number = index + 1

    if fence
      marker, length, opening_line = fence
      if line.match?(/^ {0,3}#{Regexp.escape(marker)}{#{length},}\s*$/)
        fence = nil
      end
      next
    end

    match = line.match(/^ {0,3}(`{3,}|~{3,})(.*)$/)
    if match
      marker = match[1][0]
      info = match[2]
      if marker == "`" && info.include?("`")
        errors << "#{path}:#{line_number}: backtick fence info contains a backtick"
      end
      fence = [marker, match[1].length, line_number]
      next
    end

    inline_code_spans(line).each do |content|
      next unless content.start_with?("=") && !content.start_with?("= ")

      errors << "#{path}:#{line_number}: suspicious inline code starts with =; " \
                "use <kbd>...</kbd> unless this is intentional Dataview DQL"
    end

    html_source = line.gsub(/(`+)(.*?)\1/, "")
    html_source.scan(/<code\b[^>]*>(.*?)<\/code>/i).each do |match|
      content = CGI.unescapeHTML(match.first.gsub(/<[^>]+>/, "")).strip
      next unless content.start_with?("=")

      errors << "#{path}:#{line_number}: HTML <code> starts with = and Dataview will parse it; " \
                "use <kbd>...</kbd>"
    end

    visible_lines << line.gsub(/`[^`\n]*`/, "")

    # A callout may consist only of its title. A following unquoted line is
    # outside the callout; its intended placement requires human review.
  end

  if fence
    errors << "#{path}:#{fence[2]}: unclosed #{fence[0] * fence[1]} fence"
  end

  visible = visible_lines.join
  wikilink_errors(visible).each { |error| errors << "#{path}: #{error}" }
end

if errors.empty?
  puts "Markdown structure OK: #{ARGV.length} file(s)"
  exit 0
end

warn errors.join("\n")
exit 1
