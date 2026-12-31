-- the program's own replies, made in Windows, as Mistglass reads them. luajit reply_test.lua FOLDER
local n = 0
for p in io.popen('ls "' .. arg[1] .. '"/work/[0-9]*.txt'):lines() do
    local f = io.open(p, 'rb'); local raw = f:read('*a'); f:close(); local s, k = raw:gsub('\r', ''), 0
    for w, ms in s:gmatch('(%w+%.wav) (%d+)\n') do local g = assert(io.open(arg[1] .. '/saved/' .. w, 'rb'), w); g:close(); k = k + 1 end
    assert(k > 0 and s:find('END\n', 1, true), p); assert(not raw:find('\r'), 'a \\r in ' .. p); n = n + 1
end
assert(n > 0); print(n .. ' replies read as Mistglass reads them')
