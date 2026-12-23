#!/usr/bin/env ruby
# frozen_string_literal: true

require "cgi"

write = ARGV.delete("--write")

if ARGV.empty?
  warn "Usage: ruby fix_dataview_inline_code.rb [--write] NOTE.md [NOTE.md ...]"
  exit 2
end

def safe_inline_code(content)
  escaped = content.gsub("&", "&amp;").gsub("<", "&lt;").gsub(">", "&gt;")
  "<kbd>#{escaped}</kbd>"
end

def replace_suspicious_spans(line)
  output = +""
  replacements = 0
  index = 0

  while index < line.length
    opening = line.index("`", index)
    unless opening
      output << line[index..]
      break
    end

    output << line[index...opening]
    delimiter_end = opening
    delimiter_end += 1 while delimiter_end < line.length && line[delimiter_end] == "`"
    delimiter = line[opening...delimiter_end]
    closing = line.index(delimiter, delimiter_end)

    unless closing
      output << line[opening..]
      break
    end

    content = line[delimiter_end...closing]
    if content.start_with?("=") && !content.start_with?("= ")
      output << safe_inline_code(content)
      replacements += 1
    else
      output << line[opening...(closing + delimiter.length)]
    end
    index = closing + delimiter.length
  end

  [output, replacements]
end

def replace_html_code_in_segment(segment)
  replacements = 0
  repaired = segment.gsub(/<code\b[^>]*>(.*?)<\/code>/i) do |element|
    content = Regexp.last_match(1)
    visible = CGI.unescapeHTML(content.gsub(/<[^>]+>/, "")).strip
    next element unless visible.start_with?("=")

    replacements += 1
    "<kbd>#{content}</kbd>"
  end
  [repaired, replacements]
end

def replace_unsafe_html_code(line)
  output = +""
  replacements = 0
  index = 0

  while index < line.length
    opening = line.index("`", index)
    unless opening
      repaired, count = replace_html_code_in_segment(line[index..])
      output << repaired
      replacements += count
      break
    end

    repaired, count = replace_html_code_in_segment(line[index...opening])
    output << repaired
    replacements += count

    delimiter_end = opening
    delimiter_end += 1 while delimiter_end < line.length && line[delimiter_end] == "`"
    delimiter = line[opening...delimiter_end]
    closing = line.index(delimiter, delimiter_end)

    unless closing
      repaired, count = replace_html_code_in_segment(line[opening..])
      output << repaired
      replacements += count
      break
    end

    output << line[opening...(closing + delimiter.length)]
    index = closing + delimiter.length
  end

  [output, replacements]
end

total = 0
missing = 0

ARGV.each do |path|
  unless File.file?(path)
    warn "#{path}: file not found"
    missing += 1
    next
  end

  lines = File.readlines(path, chomp: false)
  fence = nil
  changed = false

  lines.map!.with_index do |line, index|
    if fence
      marker, length = fence
      fence = nil if line.match?(/^ {0,3}#{Regexp.escape(marker)}{#{length},}\s*$/)
      next line
    end

    match = line.match(/^ {0,3}(`{3,}|~{3,})(.*)$/)
    if match
      fence = [match[1][0], match[1].length]
      next line
    end

    repaired, markdown_count = replace_suspicious_spans(line)
    repaired, html_count = replace_unsafe_html_code(repaired)
    count = markdown_count + html_count
    if count.positive?
      total += count
      changed = true
      puts "#{path}:#{index + 1}: #{count} replacement(s)"
    end
    repaired
  end

  File.write(path, lines.join) if write && changed
end

if write
  puts "Repaired #{total} Dataview inline-code conflict(s)."
  exit(missing.positive? ? 1 : 0)
end

if total.positive?
  warn "Found #{total} conflict(s); rerun with --write to repair."
  exit 1
end

exit 1 if missing.positive?

puts "No Dataview inline-code conflicts found."
