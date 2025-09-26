CREATE table "raw_users_by_posts"
(
  id           serial                                             primary key,
  user_id      int                                                not null,
  post_id      int                                                unique not null,
  title        text,
  body         text,
  extracted_at timestamp with time zone default current_timestamp
);

create table "top_users_by_posts"
(
 user_id        int                                               primary key,
 post_count     int                                               not null,
 calculated_at timestamp with time zone default current_timestamp
);
