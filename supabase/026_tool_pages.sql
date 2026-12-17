-- 026: the two tools pages, triven.fit/overlay and triven.fit/editor. Reserve those addresses (and two likely neighbours) as usernames,
-- since triven.fit/<username> is a profile, and let the page count its visits.
create or replace function public.handle_ok(h text) returns boolean
language sql immutable set search_path = public as $$
  select h ~ '^[a-z0-9][a-z0-9_-]{2,29}$' and h !~ '^[0-9]+$'
     and h not in ('about','admin','api','app','activities','activity','assets','auth','blog','club','clubs','connect','dev','editor','everyone','feed','gear',
                   'hello','help','home','img','index','join','js','log','login','logout','me','media','noreply','null','offline','official','overlay','people',
                   'privacy','relay','relays','reset','root','search','settings','signin','signup','staff','static','studio','support','system','team',
                   'terms','tools','triven','undefined','upload','user','users','video','videos','www');
$$;

create or replace function public.count_view(p_page text) returns void language plpgsql volatile security definer set search_path = public as $$
begin
  if p_page not in ('landing','app','help','privacy','terms','videos','join','link','overlay','editor') then return; end if;
  insert into page_views values ((now() at time zone 'utc')::date, p_page, 1) on conflict (day, page) do update set n = page_views.n + 1;
end $$;
