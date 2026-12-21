/*
 * The engine: one rule set for every scale.
 *
 * A being, a leg, a patch of land and a continent are all the same thing:
 * a node holding units from the fundamentals, with children and neighbours.
 * The engine knows nothing about ladybirds or continents. Worlds (in their
 * own files) only say what contact each unit gets; the engine does the rest
 * the same way everywhere:
 *
 *   - every unit feels: its own exponential growth, the contact the world gave
 *     it, and pressure handed over from touching units with the same key
 *   - a unit that escapes kills its node; whatever is inside a node whose
 *     activity has stopped stays frozen (lazy: only active branches are computed)
 *   - insisting: a child refuses its parent's action when the child holds more
 *     pressure than the parent plus the parent's tolerance; it gives in again
 *     once its pressure falls below the parent's
 *
 * If a world ever needs a rule that is not here, a premise has failed.
 */
#ifndef ENGINE_H
#define ENGINE_H

#include "unit.h"

#define MAXU 4

typedef struct Node Node;
struct Node {
    char    key[24];
    int     nu;
    char    ukey[MAXU][16];
    Unit    u[MAXU];
    double  contact[MAXU];     /* set by the world for this step, cleared after */
    double  tolerance;         /* how far a child may exceed this node before refusing */
    const Chem *chem;          /* this node's own chemistry, if its material differs; else the world's */
    double  conduct;           /* how readily this material hands pressure over (1 = fully, the default) */
    int     alive, refusing;
    int     idx;               /* position in the engine's flat list (internal) */
    Node   *parent;
    Node  **kids;  int nkids, capk;
    Node  **near;  int nnear, capn;   /* touching nodes at the same level */
};

Node  *node_new(const char *key, Node *parent);
int    node_unit(Node *n, const Chem *c, const char *ukey, double p);   /* returns unit index */
int    node_ui(const Node *n, const char *ukey);                        /* unit index or -1 */
void   node_link(Node *a, Node *b);                                     /* make two nodes touch */
void   node_clear_links(Node *n);                                       /* n touches nothing (for moving nodes) */
double node_max_p(const Node *n);                                       /* highest unit pressure */

/* Feedback for the whole tree: feel, hand over, escape. Same for every node. */
void   engine_step(Node *root, const Chem *c, double dt);

/* Insisting: does any child of n refuse n's current action? Updates refusal state. */
int    node_refuses(Node *n);

/* Pull: null's tension is low in every unit of n (fundamentals premise 13). The world says what pull does. */
int    node_pull_free(const Node *n, const Chem *c);

/* The problem a node is moving to end (premise 14): the unit with the most
   tension, if any unit is above null's near band; -1 when solved. */
int    node_problem(const Node *n, const Chem *c);

/* Print a node and its subtree as key => value. */
void   node_print(const Node *n, int indent);

#endif
