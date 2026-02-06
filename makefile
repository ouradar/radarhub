# I know, I know. Using a makefile for a single command is weird but this way I can "make clean", "make watch", etc.

CC:= $(shell which docker)
DANGLING:= $(shell $(CC) images -f dangling=true -q)
CFLAGS = -t radarhub

all:
	$(CC) compose up -d

up:
	$(CC) compose up

down:
	$(CC) compose down

clean:
	$(CC) container prune -f
	$(CC) volume rm -f radarhub_db-data radarhub_pg-admin-data
	$(CC) volume prune -f

upfresh:
	$(CC) compose up --force-recreate --remove-orphans

purge:
	$(CC) rmi $(DANGLING)
