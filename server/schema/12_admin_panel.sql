-- Админ-панель: модератор сайта управляет мероприятиями и ролями из веб-интерфейса.
-- Каждая функция сама проверяет права, поэтому снятие роли действует сразу.

CREATE FUNCTION campus_api.admin_events(p_user INT)
RETURNS TABLE (event_id INT, title VARCHAR, description VARCHAR, venue VARCHAR,
               starts_at TIMESTAMPTZ, capacity INT, registered BIGINT, checked_in BIGINT,
               organizer VARCHAR, started BOOLEAN)
LANGUAGE sql STABLE AS $$
    SELECT e.event_id, e.title, e.description, e.venue, e.starts_at, e.capacity,
           count(t.ticket_id), count(t.checked_in_at), u.username, e.starts_at <= now()
    FROM public.events e
    LEFT JOIN public.users u ON u.user_id = e.organizer_id
    LEFT JOIN public.event_tickets t ON t.event_id = e.event_id
    WHERE campus_api.is_site_moderator(p_user)
    GROUP BY e.event_id, u.username
    ORDER BY e.starts_at <= now(),
             CASE WHEN e.starts_at > now() THEN e.starts_at END,
             e.starts_at DESC, e.event_id
    LIMIT 200;
$$;

-- Вместимость нельзя сделать меньше числа уже выданных пропусков.
-- Строка мероприятия блокируется так же, как при выдаче пропуска.
CREATE FUNCTION campus_api.update_event(
    p_user INT, p_event INT, p_title TEXT, p_description TEXT, p_venue TEXT,
    p_start_local TIMESTAMP, p_capacity INT
)
RETURNS TEXT
LANGUAGE plpgsql VOLATILE AS $$
DECLARE
    target public.events%ROWTYPE;
    event_start TIMESTAMPTZ := p_start_local AT TIME ZONE 'Asia/Almaty';
BEGIN
    IF NOT campus_api.is_site_moderator(p_user) THEN RETURN 'forbidden'; END IF;
    SELECT e.* INTO target FROM public.events e WHERE e.event_id = p_event FOR UPDATE;
    IF NOT FOUND THEN RETURN 'missing'; END IF;
    IF event_start <> target.starts_at AND event_start <= clock_timestamp() THEN RETURN 'past'; END IF;
    IF p_capacity < (SELECT count(*) FROM public.event_tickets t WHERE t.event_id = p_event) THEN
        RETURN 'capacity';
    END IF;
    UPDATE public.events
    SET title = p_title, description = p_description, venue = p_venue,
        starts_at = event_start, capacity = p_capacity
    WHERE event_id = p_event;
    RETURN 'ok';
END;
$$;

-- Пропуска удаляются вместе с мероприятием (ON DELETE CASCADE).
CREATE FUNCTION campus_api.delete_event(p_user INT, p_event INT)
RETURNS TEXT
LANGUAGE plpgsql VOLATILE AS $$
BEGIN
    IF NOT campus_api.is_site_moderator(p_user) THEN RETURN 'forbidden'; END IF;
    DELETE FROM public.events WHERE event_id = p_event;
    RETURN CASE WHEN FOUND THEN 'ok' ELSE 'missing' END;
END;
$$;

CREATE FUNCTION campus_api.admin_roles(p_user INT)
RETURNS TABLE (user_id INT, username VARCHAR, full_name TEXT,
               site_moderator BOOLEAN, organizer BOOLEAN)
LANGUAGE sql STABLE AS $$
    SELECT u.user_id, u.username, u.first_name || ' ' || u.last_name,
           EXISTS (SELECT 1 FROM public.moderators m WHERE m.user_id = u.user_id AND m.access_level = 2),
           EXISTS (SELECT 1 FROM public.event_organizers o WHERE o.user_id = u.user_id)
    FROM public.users u
    WHERE campus_api.is_site_moderator(p_user)
      AND (EXISTS (SELECT 1 FROM public.moderators m WHERE m.user_id = u.user_id AND m.access_level = 2)
           OR EXISTS (SELECT 1 FROM public.event_organizers o WHERE o.user_id = u.user_id))
    ORDER BY u.username;
$$;

-- Модератор не может снять модерку с самого себя: иначе сайт может остаться без администратора.
CREATE FUNCTION campus_api.set_site_role(p_actor INT, p_username TEXT, p_role TEXT, p_enabled BOOLEAN)
RETURNS TEXT
LANGUAGE plpgsql VOLATILE AS $$
DECLARE
    target INT;
BEGIN
    IF NOT campus_api.is_site_moderator(p_actor) THEN RETURN 'forbidden'; END IF;
    SELECT u.user_id INTO target FROM public.users u WHERE u.username = p_username;
    IF NOT FOUND THEN RETURN 'user_missing'; END IF;
    IF p_role = 'moderator' THEN
        IF target = p_actor AND NOT p_enabled THEN RETURN 'self'; END IF;
        RETURN campus_api.change_moderator(p_username, p_enabled);
    ELSIF p_role = 'organizer' THEN
        IF p_enabled THEN
            INSERT INTO public.event_organizers (user_id) VALUES (target) ON CONFLICT DO NOTHING;
        ELSE
            DELETE FROM public.event_organizers WHERE user_id = target;
        END IF;
        RETURN 'ok';
    END IF;
    RETURN 'bad_role';
END;
$$;
