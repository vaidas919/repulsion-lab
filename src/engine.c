#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "engine.h"

#define HANDOVER 0.25   /* share of a pressure difference handed over per unit time */

static void push(Node ***arr, int *n, int *cap, Node *x) {
    if (*n == *cap) {
        *cap = *cap ? *cap * 2 : 4;
        *arr = realloc(*arr, sizeof(Node *) * (size_t)*cap);
    }
    (*arr)[(*n)++] = x;
}

Node *node_new(const char *key, Node *parent) {
    Node *n = calloc(1, sizeof(Node));
    snprintf(n->key, sizeof n->key, "%s", key);
    n->alive = 1;
    n->conduct = 1.0;
    n->parent = parent;
    if (parent) push(&parent->kids, &parent->nkids, &parent->capk, n);
    return n;
}

int node_unit(Node *n, const Chem *c, const char *ukey, double p) {
    int i = n->nu++;
    snprintf(n->ukey[i], sizeof n->ukey[i], "%s", ukey);
    unit_init(&n->u[i], c, p);
    return i;
}

int node_ui(const Node *n, const char *ukey) {
    for (int i = 0; i < n->nu; i++)
        if (!strcmp(n->ukey[i], ukey)) return i;
    return -1;
}

void node_link(Node *a, Node *b) {
    push(&a->near, &a->nnear, &a->capn, b);
    push(&b->near, &b->nnear, &b->capn, a);
}

void node_clear_links(Node *n) { n->nnear = 0; }

double node_max_p(const Node *n) {
    double m = 0;
    for (int i = 0; i < n->nu; i++)
        if (n->u[i].p > m) m = n->u[i].p;
    return m;
}

/* flatten the tree once per step so every node is treated the same way */
static void collect(Node *n, Node ***all, int *cnt, int *cap) {
    n->idx = *cnt;
    push(all, cnt, cap, n);
    if (!n->alive) return;          /* lazy: what is inside inert material stays frozen */
    for (int k = 0; k < n->nkids; k++) collect(n->kids[k], all, cnt, cap);
}

/* pressure handed from a to b for units with the same key, toward less */
static void handover(Node *a, Node *b, double inflow_a[MAXU], double inflow_b[MAXU], double dt) {
    if (!a->alive || !b->alive) return;
    for (int i = 0; i < a->nu; i++) {
        int j = node_ui(b, a->ukey[i]);
        if (j < 0) continue;
        double k = a->conduct < b->conduct ? a->conduct : b->conduct;   /* the weaker material sets the pace */
        double f = (a->u[i].p - b->u[j].p) * HANDOVER * k * dt;
        inflow_a[i] -= f;
        inflow_b[j] += f;
    }
}

void engine_step(Node *root, const Chem *c, double dt) {
    static Node **all; static int cap;
    int cnt = 0;
    collect(root, &all, &cnt, &cap);

    double (*inflow)[MAXU] = calloc((size_t)cnt, sizeof *inflow);
    for (int k = 0; k < cnt; k++) {
        Node *a = all[k];
        /* touching neighbours, each pair once */
        for (int m = 0; m < a->nnear; m++) {
            Node *b = a->near[m];
            if (b->idx > k) handover(a, b, inflow[k], inflow[b->idx], dt);
        }
        /* parent and child */
        for (int m = 0; a->alive && m < a->nkids; m++)
            handover(a, a->kids[m], inflow[k], inflow[a->kids[m]->idx], dt);
    }

    for (int k = 0; k < cnt; k++) {
        Node *n = all[k];
        if (!n->alive) continue;
        const Chem *cc = n->chem ? n->chem : c;    /* material decides its own chemistry */
        for (int i = 0; i < n->nu; i++) {
            unit_feel(&n->u[i], cc, n->contact[i], inflow[k][i], dt);
            n->contact[i] = 0;
            if (!n->u[i].alive) n->alive = 0;
        }
    }
    free(inflow);
}

int node_refuses(Node *n) {
    double mine = node_max_p(n);
    int any = 0;
    for (int k = 0; k < n->nkids; k++) {
        Node *c = n->kids[k];
        double theirs = node_max_p(c);
        if (!c->refusing && theirs > mine + n->tolerance) c->refusing = 1;
        else if (c->refusing && theirs < mine) c->refusing = 0;
        any |= c->refusing;
    }
    return any;
}

int node_pull_free(const Node *n, const Chem *c) {
    if (!n->alive) return 0;
    for (int i = 0; i < n->nu; i++)
        if (!unit_pull(&n->u[i], c)) return 0;   /* null's tension low in every unit */
    return 1;
}

int node_problem(const Node *n, const Chem *c) {
    int worst = -1;
    double most = c->base * 1.5;            /* the same near-null band as the unit */
    for (int i = 0; n->alive && i < n->nu; i++)
        if (n->u[i].p > most) { most = n->u[i].p; worst = i; }
    return worst;
}

void node_print(const Node *n, int indent) {
    printf("%*s%s => [", indent, "", n->key);
    for (int i = 0; i < n->nu; i++)
        printf("%s%s => %.3f", i ? ", " : "", n->ukey[i], n->u[i].p);
    if (!n->alive) printf("%salive => false", n->nu ? ", " : "");
    if (n->nkids) {
        printf("\n");
        for (int k = 0; k < n->nkids; k++) node_print(n->kids[k], indent + 2);
        printf("%*s]\n", indent, "");
    } else {
        printf("]\n");
    }
}
