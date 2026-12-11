-- Let Pandoc's Python lexer color the marked examples without changing the
-- rendering of other verbatim blocks in the manuscript.
local options = pandoc.WriterOptions{wrap_text = "none"}
local example_number = 0
local print_colors = {
  KeywordTok = "SudocodeRed",
  ControlFlowTok = "SudocodeRed",
  CommentTok = "SudocodeBlue",
  FunctionTok = "SudocodeBlue",
  BuiltInTok = "SudocodeBlue",
}

local function print_code(code)
  local begin = [=[\begin{verbatim}[commandchars=\\\{\}]]=]
  return pandoc.RawBlock("latex", begin .. "\n" .. code .. "\n\\end{verbatim}")
end

local function label_dialogue(text, escape, label)
  local lines = {}
  for line in (text .. "\n"):gmatch("(.-)\n") do
    if line:match("^1: ") and not line:match("^1: mkvar:") then
      lines[#lines + 1] = label .. escape(line:sub(3))
    else
      lines[#lines + 1] = escape(line)
    end
  end
  return table.concat(lines, "\n")
end

function CodeBlock(block)
  if block.classes:includes("sudocode-code-voice-one") then
    if FORMAT == "latex" then
      local function escape(line)
        return (line:gsub("[\\{}]", { ["\\"] = "\\textbackslash{}", ["{"] = "\\{", ["}"] = "\\}" }))
      end
      return print_code(label_dialogue(block.text, escape, "\\textcolor{SudocodeRed}{1:}"))
    elseif FORMAT:match("^epub") then
      local function escape(line)
        return (line:gsub("[&<>]", { ["&"] = "&amp;", ["<"] = "&lt;", [">"] = "&gt;" }))
      end
      local code = label_dialogue(block.text, escape, '<span class="sudocode-code-label-one">1:</span>')
      return pandoc.RawBlock("html", "<pre><code>" .. code:gsub("\n", "&#13;") .. "</code></pre>")
    end
  end

  if not block.classes:includes("sudocode-python") then
    return
  end
  if FORMAT == "latex" then
    local highlighted = pandoc.write(pandoc.Pandoc{block}, "latex", options)
    local code = highlighted:match("\\begin{Highlighting}%b[]\n(.-)\n\\end{Highlighting}")
    if code then
      code = code:gsub("\\(%a+Tok){", function(token)
        return "\\textcolor{" .. (print_colors[token] or "SudocodeInk") .. "}{"
      end)
      return print_code(code)
    end
  elseif FORMAT:match("^epub") then
    example_number = example_number + 1
    block.identifier = "python-example-" .. example_number
    local html = pandoc.write(pandoc.Pandoc{block}, "html", options)
    -- Preserve the code's indentation when the EPUB template indents its body.
    return pandoc.RawBlock("html", (html:gsub("\n(<span id=)", "&#13;%1")))
  end
end
