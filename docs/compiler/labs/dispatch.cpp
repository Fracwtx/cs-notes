#include <cassert>
struct Point { virtual int draw() const {return 1;} };
struct ColorPoint : Point { int draw() const override {return 2;} };
int main() {
    ColorPoint c;
    Point& p=static_cast<Point&>(c);
    assert(p.draw()==2);
    assert(p.Point::draw()==1);
    Point sliced=c;
    assert(sliced.draw()==1);
    assert(c.draw()==2);
}
